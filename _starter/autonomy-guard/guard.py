#!/usr/bin/env python3
"""Optional local autonomy guard. No network calls or raw event logging."""

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import time

from wire import ADAPTERS, event, meter, output

LIMITS = ("report_minutes", "report_output", "stop_idle_minutes", "stop_output")
REPORT = "途中報告の目安です。成果・作業中のこと・残りの見込みを会話で短く伝えてから続けてください。"
STOP = "自走の停止線です（{}）。成果・詰まりと理由・次の案を伝え、続けるか本人に聞いてターンを終えてください。設定を変えたり、別の入口で続けたりしないでください。"


def fingerprint(value):
    return hashlib.sha256(value.encode()).hexdigest()


def config(path):
    try:
        data = json.loads(path.read_text())
    except FileNotFoundError:
        return None
    if data.get("enabled") is not True:
        return None
    if any(type(data.get(key)) is not int or data[key] <= 0 for key in LIMITS):
        raise ValueError("invalid limits")
    if data["report_output"] >= data["stop_output"]:
        raise ValueError("invalid output limits")
    return data


def fresh(now, turn, baseline):
    return dict(start=now, artifact=now, turn=turn, baseline=baseline,
                report=[0, 0], stopped=None)


def decide(agent, payload, parsed, state, limits, now):
    phase, _, turn, tool = parsed
    reading = meter(agent, payload)
    turn = fingerprint(turn) if turn else ""
    if phase == "prompt" or state is None or (turn and state["turn"] not in ("", turn)):
        state = fresh(now, turn, reading)
    elif turn:
        state["turn"] = turn
    if phase == "prompt":
        return state, None

    tokens = max(0, reading - state["baseline"])
    idle = max(0, now - state["artifact"])
    if tokens >= limits["stop_output"]:
        state["stopped"] = state["stopped"] or "出力の上限"
    if idle >= limits["stop_idle_minutes"] * 60 and phase != "post":
        state["stopped"] = state["stopped"] or "成果が見えない時間の上限"
    if state["stopped"]:
        if phase == "pre" and tool not in ADAPTERS[agent].questions:
            return state, ("deny", STOP.format(state["stopped"]))
        if phase == "tick":
            return state, ("notify", STOP.format(state["stopped"]))
        return state, None

    if phase == "post" and ADAPTERS[agent].artifact(payload, tool):
        state["artifact"] = now
    if phase != ADAPTERS[agent].notify_at:
        return state, None
    steps = [int(max(0, now - state["start"]) // (60 * limits["report_minutes"])),
             tokens // limits["report_output"]]
    if any(step > prev for step, prev in zip(steps, state["report"])):
        state["report"] = [max(step, prev) for step, prev in zip(steps, state["report"])]
        if agent == "hermes":
            return state, ("deny", REPORT + " 報告したら、この操作を再試行できます。")
        return state, ("notify", REPORT)
    return state, None


def run(agent, payload, root, now):
    limits = config(root / "config.json")
    if limits is None:
        return None
    parsed = event(agent, payload)
    if parsed is None:
        return None
    _, session, _, _ = parsed
    directory = root / "state"
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = directory / (fingerprint(agent + ":" + session) + ".json")
    with path.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            state = json.loads(path.read_text())
        except FileNotFoundError:
            state = None
        state, result = decide(agent, payload, parsed, state, limits, now)
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(state))
        temporary.replace(path)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=["shared", *ADAPTERS], required=True)
    args = parser.parse_args()
    agent = args.agent
    os.umask(0o077)
    payload, result = {}, None
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            raise ValueError("invalid event")
        if agent == "shared":
            if "cursor_version" in payload or "conversation_id" in payload or payload.get("hook_event_name", "") in (
                "beforeSubmitPrompt", "preToolUse", "postToolUse"
            ):
                agent = "cursor"
            elif any(key in payload for key in ("sessionId", "promptId", "toolName")):
                agent = "grok"
            else:
                agent = "claude"
        result = run(agent, payload, Path.home() / ".wiki-autonomy-guard", time.time())
    except Exception:
        print("wiki-autonomy-guard: 判定できませんでした。文章の指針を使ってください。", file=sys.stderr)
    reply = output(agent, payload, result)
    if reply is not None:
        print(json.dumps(reply, ensure_ascii=False))


if __name__ == "__main__":
    main()
