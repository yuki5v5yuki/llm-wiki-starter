import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from wiki_lint_frontmatter import UnverifiedYAML, read_document


class FrontmatterTests(unittest.TestCase):
    def test_nested_keys_do_not_override_top_level(self):
        document = read_document("""type: concept
metadata:
  - type: source
    tags: [inner]
tags: [outer]
""")
        self.assertEqual(document, {
            "type": "concept", "tags": ["outer"],
            "metadata": [{"type": "source", "tags": ["inner"]}],
        })

    def test_lists_comments_quotes_and_types(self):
        document = read_document("""tags: [no, "no", 007, "007", # a comment
  {"note": "text # text"}, ~]
sources: # indentless list
- '[[Bob''s note]]' # outside the string
confidence: 0.75
updated_at: 2026-12-15
""")
        self.assertEqual(document["tags"], [False, "no", 7, "007", {"note": "text # text"}, None])
        self.assertIs(document["tags"][0], False)
        self.assertEqual(document["sources"], ["[[Bob's note]]"])
        self.assertEqual(document["confidence"], 0.75)
        self.assertEqual(document["updated_at"], date(2026, 12, 15))
        self.assertEqual(read_document('confidence: "0.75"')["confidence"], "0.75")

    def test_multiline_values(self):
        document = read_document('''type: >-
  concept
sources:
  - >-
    [[some long
    source title]]
title: "one
two"
notes: |-
  first line
  # second line
''')
        self.assertEqual(document, {
            "type": "concept", "sources": ["[[some long source title]]"],
            "title": "one two", "notes": "first line\n# second line",
        })

    def test_ambiguous_or_malformed_yaml_is_unverified(self):
        for block in (
            'tags: [one, two', 'type: "source" extra', 'title: unquoted: text',
            'type: concept\n sources: [one]', 'updated_at: 2026-02-30',
            'type: concept\n\ttags: []', 'base: &BASE {type: concept}\n<<: *BASE',
            'confidence: !!float "0.9"',
        ):
            with self.subTest(block=block), self.assertRaises(UnverifiedYAML):
                read_document(block)


class LintCommandTests(unittest.TestCase):
    def test_independent_findings_and_pending_exit_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            concepts = root / "20_concepts"
            concepts.mkdir()
            articles = root / "10_sources" / "articles"
            articles.mkdir(parents=True)
            (concepts / "BAD.md").write_text(
                "---\ntags: [missing\n---\n[[broken]]\n" + "text\n" * 10, encoding="utf-8",
            )
            healthy = concepts / "one.md"
            contents = ('---\ntype: concept\ntags: []\nupdated_by: codex\nupdated_at: 2026-01-01\n'
                        'confidence: 0.75\nsources: ["[[absent]]", "[[other]]"]\n---\n')
            healthy.write_text(contents, encoding="utf-8")
            command = [sys.executable, "-E", "-S", str(SCRIPTS / "wiki-lint.py"), "--root", directory]
            result = subprocess.run(
                [*command, "--format", "json", "--check-all", "--bloat-threshold", "12"],
                capture_output=True,
            )
            self.assertEqual(result.returncode, 2, result.stderr)
            report = json.loads(result.stdout)
            findings = {(row["path"], row["code"]) for row in report["findings"]}
            self.assertIn(("20_concepts/BAD.md", "frontmatter.unverified"), findings)
            self.assertIn(("20_concepts/BAD.md", "naming.invalid"), findings)
            self.assertIn(("20_concepts/BAD.md", "links.broken"), findings)
            self.assertIn(("20_concepts/BAD.md", "bloated.note"), findings)
            self.assertIn(("20_concepts/one.md", "sources.missing"), findings)
            self.assertIn(("10_sources/articles", "orphan.unverified"), findings)
            self.assertEqual(report["summary"]["error"], 0)
            self.assertEqual(report["summary"]["pending"], 2)

            result = subprocess.run([*command, "--quiet"], capture_output=True)
            self.assertEqual((result.returncode, result.stderr.strip()), (2, b"errors=0 total=1 pending=1"))

            healthy.write_text(contents.replace("type: concept", "type: [concept]"), encoding="utf-8")
            result = subprocess.run([*command, "--format", "json"], capture_output=True)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(json.loads(result.stdout)["summary"]["error"], 1)


if __name__ == "__main__":
    unittest.main()
