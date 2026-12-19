"""Convert six local hook formats to the small set of events the guard uses."""

from contextlib import closing
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sqlite3
from urllib.parse import quote


@dataclass
class Adapter:
    writes: set
    shells: set
    questions: set
    notify_at: str = "post"

    def artifact(self, payload, tool):
        if tool not in self.writes and tool not in self.shells:
            return False
        extra = payload.get("extra") or {}
        if payload.get("error") or extra.get("error"):
            return False
        result = payload.get("tool_response", payload.get("toolResult",
                 payload.get("tool_output", payload.get("result", extra.get("result")))))
        if isinstance(result, str):
            try:
                result = json.loads(result)
            except ValueError:
                pass
        if isinstance(result, dict):
            codes = [result.get(key) for key in ("exit_code", "exitCode", "returncode")]
            if any(code not in (0, "0", None) for code in codes):
                return False
            if result.get("isError") or result.get("error") or result.get("success") is False:
                return False
        else:
            codes = []
        if tool in self.writes:
            return True
        args = payload.get("tool_input") or payload.get("toolInput") or (payload.get("toolCall") or {}).get("args") or {}
        command = args.get("command") or args.get("CommandLine") or ""
        return (any(code in (0, "0") for code in codes)
                and re.fullmatch(r"\s*git(?: -[cC] [^\s;&|<>]+)* commit(?: [^;&|<>\n]*)?\s*", command) is not None)


ADAPTERS = {
    "claude": Adapter({"Write", "Edit", "NotebookEdit", "SendUserFile"}, {"Bash"}, {"AskUserQuestion"}),
    "codex": Adapter({"apply_patch"}, {"Bash"}, {"request_user_input"}),
    "cursor": Adapter({"Write", "StrReplace", "Edit", "MultiEdit"}, {"Shell"}, {"AskQuestion", "AskUserQuestion"}),
    "grok": Adapter({"write", "search_replace", "Write", "Edit"}, {"run_terminal_command", "Bash"}, {"ask_user_question", "AskUserQuestion"}),
    "antigravity": Adapter({"write_file", "edit_file", "write_to_file", "replace_file_content"}, {"run_command"}, {"ask_user"}, "tick"),
    "hermes": Adapter({"write_file", "patch"}, {"terminal"}, {"clarify"}, "pre"),
}

COMMON_EVENTS = {"UserPromptSubmit": "prompt", "PreToolUse": "pre", "PostToolUse": "post"}
CURSOR_EVENTS = {"beforeSubmitPrompt": "prompt", "preToolUse": "pre", "postToolUse": "post"}
HERMES_EVENTS = {"pre_llm_call": "prompt", "pre_tool_call": "pre", "post_tool_call": "post"}


def event(agent, p):
    name = p.get("hook_event_name")
    session, turn, tool = p.get("session_id"), p.get("turn_id"), p.get("tool_name")
    phase = COMMON_EVENTS.get(name)
    if agent == "cursor":
        phase = CURSOR_EVENTS.get(name, phase)
        session = p.get("conversation_id") or session
        turn = p.get("generation_id")
    elif agent == "grok":
        session = p.get("sessionId") or session
        tool = p.get("toolName") or tool
        turn = p.get("promptId")
        phase = phase or {"user_prompt_submit": "prompt", "pre_tool_use": "pre",
                          "post_tool_use": "post"}.get(p.get("hookEventName"))
    elif agent == "antigravity":
        session = p.get("conversationId")
        tool = (p.get("toolCall") or {}).get("name")
        name = p.get("hookEventName")
        if name == "PreInvocation":
            phase = "prompt" if p.get("invocationNum") in (0, "0") else "tick"
        else:
            phase = {"PreToolUse": "pre", "PostToolUse": "post"}.get(name)
    elif agent == "hermes":
        phase = HERMES_EVENTS.get(name)
        session = f"{p.get('profile', '')}:{session}" if session else None
        turn = (p.get("extra") or {}).get("turn_id")
    if phase and isinstance(session, str) and session:
        return phase, session, turn if isinstance(turn, str) else "", tool


def amount(value):
    return value if type(value) is int and value >= 0 else 0


def read_rows(path):
    if not path:
        return
    try:
        with Path(path).expanduser().open("rb") as stream:
            for line in stream:
                if not line.endswith(b"\n"):
                    break
                try:
                    row = json.loads(line)
                except (ValueError, UnicodeError):
                    continue
                if isinstance(row, dict):
                    yield row
    except OSError:
        return


def count_transcript(agent, rows):
    totals = {}
    for index, row in enumerate(rows):
        if agent == "codex":
            p = row.get("payload") or {}
            if row.get("type") == "event_msg" and p.get("type") == "token_count":
                usage = (p.get("info") or {}).get("total_token_usage") or {}
                if "output_tokens" in usage:
                    totals["cumulative"] = amount(usage["output_tokens"])
        elif agent == "claude" and row.get("type") == "assistant" and not row.get("isSidechain"):
            msg = row.get("message") or {}
            key = msg.get("id") or row.get("uuid") or index
            val = amount((msg.get("usage") or {}).get("output_tokens"))
            totals[key] = max(totals.get(key, 0), val)
        elif agent == "antigravity" and row.get("type") == "PLANNER_RESPONSE":
            key = row.get("step_index", index)
            totals[key] = max(totals.get(key, 0), amount(row.get("output_tokens")))
        elif agent == "cursor" and row.get("role") == "assistant":
            content = (row.get("message") or {}).get("content") or []
            chars = sum(len(c.get("text") or "") for c in content if isinstance(c, dict))
            totals[index] = chars // 2
    return sum(totals.values())


def meter(agent, p):
    if agent == "grok":
        sid = p.get("sessionId") or p.get("session_id") or ""
        if not re.fullmatch(r"[\w-]+", sid):
            return 0
        cwd = p.get("cwd") or p.get("workspaceRoot") or ""
        path = Path.home() / ".grok/sessions" / quote(cwd, safe="") / sid / "usage.json"
        try:
            return amount(json.loads(path.read_text())["session"]["outputTokens"])
        except (OSError, ValueError, KeyError):
            return 0
    if agent == "hermes":
        home = Path.home() / ".hermes"
        profile = p.get("profile") or "default"
        if not re.fullmatch(r"[\w-]+", profile):
            return 0
        path = Path.home() / ".hermes/profiles" / profile / "state.db"
        if not path.exists() and profile == "default":
            path = home / "state.db"
        try:
            with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.2)) as conn:
                row = conn.execute("SELECT output_tokens FROM sessions WHERE id = ?", (p.get("session_id"),)).fetchone()
                return amount(row[0]) if row else 0
        except sqlite3.Error:
            return 0
    return count_transcript(agent, read_rows(p.get("transcriptPath") or p.get("transcript_path")))


def output(agent, p, result):
    if not result:
        return {} if agent in ("cursor", "antigravity") else None
    action, message = result
    if agent == "cursor":
        if action == "deny":
            return {"permission": "deny", "user_message": message, "agent_message": message}
        return {"additional_context": message}
    if agent == "antigravity":
        if action == "deny":
            return {"decision": "deny", "reason": message}
        return {"injectSteps": [{"systemMessage": {"systemMessage": message}}]}
    if agent == "hermes":
        return {"decision": "block", "reason": message}
    name = "PreToolUse" if action == "deny" else "PostToolUse"
    fields = {"permissionDecision": "deny", "permissionDecisionReason": message} if action == "deny" else {
        "additionalContext": message
    }
    return {"hookSpecificOutput": {"hookEventName": name, **fields}}
