"""Exercise Wiki path limits and benchmark comparison without external services."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parent.parent
PATHS = REPO / "scripts/wiki-paths.py"
BENCH = REPO / "scripts/wiki-bench.py"
TRIALS = REPO / "_starter/examples/wiki-bench/trials.tsv"


class WikiPathsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Test Owner")
        self.git("config", "user.email", "noreply@openai.com")
        self.blob = self.git("hash-object", "-w", "--stdin", stdin="sample\n").stdout.strip()

    def run_command(self, *args, stdin=None, check=False):
        return subprocess.run(args, cwd=self.root, input=stdin, capture_output=True,
                              encoding="utf-8", check=check)

    def git(self, *args, stdin=None):
        return self.run_command("git", *args, stdin=stdin, check=True)

    def stage_names(self, *names):
        index_rows = "".join(f"100644 {self.blob}\t{name}\x00" for name in names)
        self.git("update-index", "-z", "--index-info", stdin=index_rows)

    def check_paths(self, *args):
        return self.run_command(sys.executable, str(PATHS), "check", *args)

    def test_multibyte_new_filename_includes_markdown_extension(self):
        self.stage_names("文" * 59 + ".md")  # 180 bytes
        self.assertEqual(self.check_paths().returncode, 0)
        self.stage_names("文" * 59 + "a.md")  # 181 bytes
        result = self.check_paths()
        self.assertEqual(result.returncode, 1)
        self.assertIn("180 bytes (181)", result.stderr)

    def test_git_index_and_committed_tree_apply_separate_limits(self):
        self.stage_names("x" * 255 + "/old.md")
        self.git("commit", "-qm", "legacy")
        self.stage_names("x" * 255 + "/new.md")
        self.assertEqual(self.check_paths().returncode, 0)
        self.git("commit", "-qm", "new note in existing folder")
        self.assertEqual(self.check_paths("--ref", "HEAD").returncode, 0)

        self.stage_names("y" * 256 + "/unsafe.md")
        self.git("commit", "-qm", "legacy too long")
        check = self.check_paths()
        self.assertEqual(check.returncode, 1)
        self.assertIn("255 bytes (256)", check.stderr)

    def test_existing_legacy_commit_has_no_exemption_against_earlier_tree(self):
        self.stage_names("seed.md")
        self.git("commit", "-qm", "baseline")
        self.stage_names("x" * 180 + ".md")
        self.git("commit", "-qm", "add name over 180")
        self.git("commit", "--allow-empty", "-qm", "latest")
        self.assertEqual(self.check_paths("--ref", "HEAD").returncode, 0)
        result = self.check_paths("--ref", "HEAD", "--against", "HEAD~2")
        self.assertEqual(result.returncode, 1)
        self.assertIn("180 bytes (183)", result.stderr)

    def test_generated_article_name_truncates_and_avoids_collisions(self):
        title = "情報" * 60
        args = (sys.executable, str(PATHS), "article-name", "--directory", ".",
                "--id", "sample", "--", title)
        first = self.run_command(*args, check=True).stdout.strip()
        self.assertEqual(len(first.encode("utf-8")), 180)
        (self.root / first).touch()
        second = self.run_command(*args, check=True).stdout.strip()
        self.assertLessEqual(len(second.encode("utf-8")), 180)
        self.assertTrue(second.endswith(" sample.md"))
        (self.root / second).touch()
        third = self.run_command(*args, check=True).stdout.strip()
        self.assertTrue(third.endswith(" sample-2.md"))


class WikiBenchTest(unittest.TestCase):
    def run_bench(self, path):
        return subprocess.run([sys.executable, str(BENCH), str(path)], capture_output=True,
                              encoding="utf-8")

    def test_comparison_displays_errors_and_averages_for_completed_trials(self):
        result = self.run_bench(TRIALS)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("q1\tbefore\t2/3\t1\t1200.0\t12.00", result.stdout)
        self.assertIn("q1\tafter\t4/4\t0\t600.0\t8.50", result.stdout)

    def test_rejects_unmatched_questions_and_trial_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trials.tsv"
            rows = TRIALS.read_text(encoding="utf-8").splitlines()
            for trial_rows in (rows[:-1], rows[:-1] + ["after\tq2\tcorrect\t500\t7"]):
                path.write_text("\n".join(trial_rows), encoding="utf-8")
                result = self.run_bench(path)
                self.assertEqual(result.returncode, 2)
                self.assertIn("equal counts", result.stderr)


if __name__ == "__main__":
    unittest.main()
