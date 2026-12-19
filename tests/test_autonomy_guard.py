import json
import os
from pathlib import Path
import shlex
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.parse import quote


GUARD = Path(__file__).resolve().parents[1] / "_starter" / "autonomy-guard"
CASES = {
    "claude": ("shared.json", ["UserPromptSubmit", "PreToolUse", "PostToolUse"], "Write"),
    "grok": ("shared.json", ["UserPromptSubmit", "PreToolUse", "PostToolUse"], "write"),
    "cursor": ("cursor.json", ["beforeSubmitPrompt", "preToolUse", "postToolUse"], "Write"),
    "codex": ("codex.json", ["UserPromptSubmit", "PreToolUse", "PostToolUse"], "apply_patch"),
    "antigravity": ("antigravity.json", ["PreInvocation", "PreToolUse", "PostToolUse"], "write_file"),
    "hermes": ("hermes.yaml", ["pre_llm_call", "pre_tool_call", "post_tool_call"], "write_file"),
}


class GuardTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.root = self.home / ".wiki-autonomy-guard"
        self.root.mkdir()
        self.settings = self.root / "config.json"
        config = json.loads((GUARD / "config.example.json").read_text())
        self.assertFalse(config["enabled"])
        config.update(report_output=10, stop_output=20)
        self.config = config
        self.transcript = self.home / "demo.jsonl"

    def command(self, agent, event, shared=False):
        name = "shared.json" if shared else CASES[agent][0]
        path = GUARD / "examples" / name
        if name == "hermes.yaml":
            lines = path.read_text().splitlines()
            index = lines.index(f"  {event}:")
            command = lines[index + 1].split("command: '", 1)[1][:-1]
        else:
            config = json.loads(path.read_text())
            if agent == "antigravity":
                hooks = config["wiki-autonomy-guard"]
            else:
                hooks = config["hooks"]
            entry, = hooks[event]
            handler = entry["hooks"][0] if "hooks" in entry else entry
            command = handler["command"]
        python, script, *args = shlex.split(command)
        self.assertTrue(python.startswith("/example/"))
        self.assertEqual(Path(script).name, "guard.py")
        return [sys.executable, str(GUARD / "guard.py"), *args]

    def call(self, agent, phase, tool="", new=False, shared=False, **extra):
        prompt, pre, post = CASES[agent][1]
        name = {"prompt": prompt, "pre": pre, "post": post, "tick": prompt}[phase]
        turn = "new" if new else "first"
        data = dict(session_id="synthetic-session", hook_event_name=name, tool_name=tool,
                    transcript_path=str(self.transcript), tool_input={"content": "synthetic body"})
        if agent == "cursor":
            data.update(conversation_id="synthetic-session", generation_id=turn)
        if agent == "codex":
            data["turn_id"] = turn
        if agent == "grok":
            data.update(sessionId="synthetic-session", promptId=turn, hookEventName=name)
        if agent == "antigravity":
            data = dict(hookEventName=name, conversationId="synthetic-session",
                        invocationNum=0 if phase == "prompt" else 1, transcriptPath=str(self.transcript),
                        toolCall={"name": tool, "args": {"content": "synthetic body"}})
        if agent == "hermes":
            data.update(profile="example", extra={"turn_id": turn})
        data.update(extra)
        registration = CASES["claude"][1][1] if shared and agent == "cursor" else name
        result = subprocess.run(self.command(agent, registration, shared=shared), input=json.dumps(data),
                                env={**os.environ, "HOME": str(self.home), "PYTHONDONTWRITEBYTECODE": "1"},
                                text=True, capture_output=True, check=True, timeout=5)
        return json.loads(result.stdout or "{}"), result.stderr

    def write_usage(self, agent, count):
        if agent == "grok":
            path = self.home / ".grok/sessions" / quote("", safe="") / "synthetic-session" / "usage.json"
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(json.dumps({"session": {"outputTokens": count}}))
            return
        if agent == "hermes":
            path = self.home / ".hermes/profiles/example/state.db"
            path.parent.mkdir(exist_ok=True, parents=True)
            with sqlite3.connect(path) as conn:
                conn.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, output_tokens INTEGER)")
                conn.execute("INSERT OR REPLACE INTO sessions VALUES (?, ?)", ("synthetic-session", count))
            return
        row = {
            "claude": {"type": "assistant", "message": {"id": "demo", "usage": {"output_tokens": count}}},
            "codex": {"type": "event_msg", "payload": {"type": "token_count", "info": {
                "total_token_usage": {"output_tokens": count}}}},
            "cursor": {"role": "assistant", "message": {"content": [{"text": "a" * (count * 2)}]}},
            "antigravity": {"type": "PLANNER_RESPONSE", "step_index": 0, "output_tokens": count},
        }[agent]
        self.transcript.write_text(json.dumps(row) + "\n")

    def test_six_registered_commands(self):
        for agent, (_, _, write) in CASES.items():
            with self.subTest(agent=agent):
                self.config["enabled"] = False
                self.settings.write_text(json.dumps(self.config))
                self.assertEqual(self.call(agent, "pre"), ({}, ""))
                self.write_usage(agent, 0)
                self.config["enabled"] = True
                self.settings.write_text(json.dumps(self.config))
                self.assertEqual(self.call(agent, "prompt"), ({}, ""))
                self.assertEqual(self.call(agent, "pre", "read"), ({}, ""))
                path = max((self.root / "state").glob("*.json"), key=lambda p: p.stat().st_mtime_ns)
                state = json.loads(path.read_text())
                state["artifact"] = time.time() - 60 * 85
                path.write_text(json.dumps(state))
                self.assertEqual(self.call(agent, "post", write, error="synthetic failure"), ({}, ""))
                self.assertLess(json.loads(path.read_text())["artifact"], time.time() - 60 * 80)
                self.assertEqual(self.call(agent, "post", write), ({}, ""))
                self.assertGreater(json.loads(path.read_text())["artifact"], time.time() - 10)

                signal = {"hermes": "pre", "antigravity": "tick"}.get(agent, "post")
                self.write_usage(agent, 9)
                self.assertEqual(self.call(agent, signal, "read"), ({}, ""))
                self.write_usage(agent, 10)
                note, err = self.call(agent, signal, "read")
                self.assertFalse(err)
                self.assertIn("途中報告", json.dumps(note, ensure_ascii=False))
                self.assertEqual(self.call(agent, signal, "read"), ({}, ""))
                self.write_usage(agent, 20)
                warning, _ = self.call(agent, "pre", "read")
                self.assertIn("停止線", json.dumps(warning, ensure_ascii=False))
                self.assertTrue(self.call(agent, "pre", write)[0])
                self.assertEqual(self.call(agent, "prompt", new=True), ({}, ""))
                self.assertEqual(self.call(agent, "pre", write, new=True), ({}, ""))

                state = json.loads(path.read_text())
                state["start"] = time.time() - 31 * 60
                path.write_text(json.dumps(state))
                note, _ = self.call(agent, signal, "read", new=True)
                self.assertIn("途中報告", json.dumps(note, ensure_ascii=False))
                state = json.loads(path.read_text())
                state["artifact"] = time.time() - 91 * 60
                path.write_text(json.dumps(state))
                warning, _ = self.call(agent, "pre", "read", new=True)
                self.assertIn("成果が見えない", json.dumps(warning, ensure_ascii=False))
                stored = path.read_text()
                for private in ("synthetic-session", "synthetic body", str(self.home)):
                    self.assertNotIn(private, stored + path.name)

    def test_shared_cursor_and_invalid_setting(self):
        self.config.update(enabled=True, stop_output=0)
        self.settings.write_text(json.dumps(self.config))
        reply, error = self.call("cursor", "pre", shared=True)
        self.assertEqual(reply, {})
        self.assertIn("判定できません", error)
        self.assertFalse((self.root / "state").exists())
        self.config["stop_output"] = 20
        self.settings.write_text(json.dumps(self.config))
        self.assertEqual(self.call("cursor", "pre", shared=True), ({}, ""))
        self.assertEqual(len(list((self.root / "state").glob("*.json"))), 1)
