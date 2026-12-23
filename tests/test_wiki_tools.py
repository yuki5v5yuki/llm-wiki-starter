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
        self.assertEqual(result.stderr, "")
        rows = json.loads(result.stdout)
        self.assertEqual(
            [row["path"] for row in rows],
            ["50_meta/decisions/0002-example.md", "20_concepts/all.md", "20_concepts/partial.md"],
        )
        self.assertTrue(rows[2]["excerpt"].startswith("[欠けた語: [例]] "))
        self.assertFalse(rows[0]["excerpt"].startswith("[欠けた語:"))

    @unittest.skipUnless(shutil.which("rg"), "ripgrep is not installed")
    def test_search_reports_partial_only_and_a_term_absent_from_scope(self):
        concepts = self.root / "20_concepts"
        (concepts / "clock.md").write_text("# ゼンマイ\n振り子\n", encoding="utf-8")
        (concepts / "dial.md").write_text("# 文字盤\n振り子\n", encoding="utf-8")
        (self.root / "50_meta" / "profile.md").write_text("振り子 星形の歯車\n", encoding="utf-8")
        excluded = concepts / "docs"
        excluded.mkdir()
        (excluded / "draft.md").write_text("振り子 星形の歯車\n", encoding="utf-8")

        result = self.run_tool(SEARCH, "振り子 星形の歯車", "--format", "tsv")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            result.stderr.splitlines(),
            ["全部の語を含むノートはありません。以下は1語欠けた候補です"
             "（検索対象のどのノートにも無い語: 星形の歯車）"],
        )
        header, *rows = [line.split("\t") for line in result.stdout.splitlines()]
        self.assertEqual(header, ["path", "title", "type", "confidence", "updated_at", "hits", "excerpt"])
        self.assertEqual({row[0] for row in rows}, {"20_concepts/clock.md", "20_concepts/dial.md"})
        self.assertTrue(all(row[-1].startswith("[欠けた語: 星形の歯車] ") for row in rows))

        result = self.run_tool(SEARCH, "振り子 ゼンマイ 文字盤", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            result.stderr.splitlines(),
            ["全部の語を含むノートはありません。以下は1語欠けた候補です"],
        )

        result = self.run_tool(SEARCH, "振り子 星形の歯車 月形の歯車", "--format", "json")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout), [])
        self.assertEqual(result.stderr, "")

    @unittest.skipUnless(shutil.which("rg"), "ripgrep is not installed")
    def test_search_with_no_scope_does_not_search_the_working_directory(self):
        empty = self.root / "empty"
        empty.mkdir()
        self.root = empty
        for query in ("wiki-search", "wiki-search ripgrep"):
            with self.subTest(query=query):
                result = self.run_tool(SEARCH, query, "--format", "json")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertEqual(json.loads(result.stdout), [])
                self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
