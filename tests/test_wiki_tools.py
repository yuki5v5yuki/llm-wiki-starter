#!/usr/bin/env python3
"""Bundled tools work on the offline Hello Wiki shape."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
LINT = REPO / "scripts" / "wiki-lint.py"
SEARCH = REPO / "scripts" / "wiki-search.py"
EXAMPLE = REPO / "_starter" / "examples" / "hello-wiki"


class WikiToolsSmokeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "00_inbox").mkdir()
        (self.root / "10_sources" / "articles").mkdir(parents=True)
        (self.root / "20_concepts" / "getting-started").mkdir(parents=True)
        (self.root / "30_projects").mkdir()
        (self.root / "50_meta").mkdir()
        shutil.copytree(REPO / "50_meta" / "decisions", self.root / "50_meta" / "decisions")

        for source in (EXAMPLE / "sources").glob("*.md"):
            shutil.copy2(source, self.root / "10_sources" / "articles" / source.name)
        shutil.copy2(
            EXAMPLE / "expected" / "state-change-notifications.md",
            self.root / "20_concepts" / "getting-started" / "state-change-notifications.md",
        )
        shutil.copy2(REPO / "00_inbox" / "urls.md", self.root / "00_inbox" / "urls.md")

        (self.root / "INDEX.md").write_text("# Test Wiki\n", encoding="utf-8")
        (self.root / "50_meta" / "glossary.md").write_text(
            "---\ntype: meta\ntags: [test]\nupdated_by: human\nupdated_at: 2026-09-04\n---\n\n# Glossary\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, *args):
        env = os.environ.copy()
        env["WIKI_ROOT"] = str(self.root)
        return subprocess.run(
            [sys.executable, *map(str, args)],
            cwd=REPO,
            env=env,
            capture_output=True,
            text=True,
            timeout=15,
        )

    def test_lint_accepts_hello_wiki_and_url_intake(self):
        result = self.run_tool(LINT, "--quiet")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("errors=0", result.stderr)

    def test_lint_requires_decisions_directory(self):
        decisions = self.root / "50_meta" / "decisions"
        sample = next(decisions.glob("0001-*.md"))
        sample.rename(decisions.parent / sample.name)
        result = self.run_tool(LINT, "--format", "json")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("placement.decision", result.stdout)

    @unittest.skipUnless(shutil.which("rg"), "ripgrep is not installed")
    def test_search_finds_compiled_concept(self):
        result = self.run_tool(SEARCH, "状態変化", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        rows = json.loads(result.stdout)
        self.assertEqual(rows[0]["path"], "20_concepts/getting-started/state-change-notifications.md")

    @unittest.skipUnless(shutil.which("rg"), "ripgrep is not installed")
    def test_multiword_literal_search_ranks_decisions_and_checks_the_whole_note(self):
        decisions = self.root / "50_meta" / "decisions"
        decision = decisions / "0002-example.md"
        decision.write_text(
            "---\ntype: decision\nupdated_at: 2026-01-01\n---\n"
            "# 受付と締め切り [例]\n"
            "受付\n受付\n受付\n締め切り\n",
            encoding="utf-8",
        )
        concepts = self.root / "20_concepts"
        (concepts / "all.md").write_text(
            "# 手順\n受付\n受付\n受付\n締め切り [例]\n",
            encoding="utf-8",
        )
        (concepts / "partial.md").write_text("# 受付\n締め切り 例\n", encoding="utf-8")
        excluded = concepts / "docs"
        excluded.mkdir()
        (excluded / "draft.md").write_text("# 受付 締め切り [例]\n", encoding="utf-8")
        result = self.run_tool(SEARCH, "[例] 締め切り 受付", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            [row["path"] for row in json.loads(result.stdout)],
            ["50_meta/decisions/0002-example.md", "20_concepts/all.md"],
        )

    @unittest.skipUnless(shutil.which("rg"), "ripgrep is not installed")
    def test_search_with_no_scope_does_not_search_the_working_directory(self):
        empty = self.root / "empty"
        empty.mkdir()
        self.root = empty
        result = self.run_tool(SEARCH, "wiki-search", "--format", "json")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout), [])


if __name__ == "__main__":
    unittest.main()
