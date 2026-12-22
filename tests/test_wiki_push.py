import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class WikiPushTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.url = str(self.root / "receiver.git")
        self.git("init", "-q", "--bare", self.url)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Wiki test")
        self.git("config", "user.email", "noreply@openai.com")
        (self.root / "scripts").mkdir()
        shutil.copy(ROOT / "scripts/wiki-paths.py", self.root / "scripts")
        self.git("remote", "add", "origin", self.url)
        self.base = self.commit("base")
        self.git("push", "origin", "main")

    def run_command(self, *args, check=True):
        return subprocess.run(args, cwd=self.root, capture_output=True, text=True,
                              check=check)

    def git(self, *args):
        return self.run_command("git", *args).stdout.strip()

    def commit(self, message):
        self.git("commit", "--allow-empty", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def sync(self, *args):
        return self.run_command(sys.executable, str(ROOT / "scripts/wiki-push.py"),
                                "origin", "main", self.url, *args, check=False)

    def refs(self):
        return self.git("ls-remote", "origin", "refs/heads/main", "refs/tags/compile-test")

    def test_older_unreviewed_and_held_commits_block_branch_and_tag(self):
        held = self.commit("local notes\n\nWiki-Sync: hold")
        latest = self.commit("reviewed change")
        self.git("tag", "compile-test")
        self.assertIn(held, self.sync("--tag", "compile-test").stdout)
        unreviewed = self.sync("--tag", "compile-test", "--send", "--allow", latest)
        self.assertIn("without explicit approval", unreviewed.stderr)
        forbidden = self.sync("--tag", "compile-test", "--send", "--allow", latest, held)
        self.assertIn("hold", forbidden.stderr)
        self.assertEqual(self.refs(), f"{self.base}\trefs/heads/main")

    def test_branch_and_annotated_tag_send_once_then_retry(self):
        latest = self.commit("reviewed change")
        self.git("tag", "-am", "compiled", "compile-test")
        args = ("--tag", "compile-test", "--send", "--allow", latest)
        first = self.sync(*args)
        self.assertEqual(first.returncode, 0, first.stderr)
        sent = self.refs()
        self.assertIn(f"{latest}\trefs/heads/main", sent)
        self.assertIn("refs/tags/compile-test", sent)
        retry = self.sync(*args)
        self.assertEqual(retry.returncode, 0, retry.stderr)
        self.assertIn("Already synchronized", retry.stdout)
        self.assertEqual(self.refs(), sent)

    def test_conflicting_tag_blocks_branch(self):
        self.git("tag", "compile-test")
        self.git("push", "origin", "refs/tags/compile-test")
        latest = self.commit("reviewed change")
        self.git("tag", "-f", "compile-test")
        before = self.refs()
        result = self.sync("--tag", "compile-test", "--send", "--allow", latest)
        self.assertIn("different tag", result.stderr)
        self.assertEqual(self.refs(), before)

    def test_unapproved_push_url_stops_before_sending(self):
        latest = self.commit("reviewed change")
        self.git("remote", "set-url", "--push", "origin", "other.git")
        result = self.sync("--send", "--allow", latest)
        self.assertIn("differs from the approved URL", result.stderr)
        self.assertNotIn(latest, self.refs())
