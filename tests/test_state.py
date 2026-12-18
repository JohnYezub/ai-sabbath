import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "ai-sabbath/scripts/state.py"


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "first repo"
        self.repo.mkdir()
        self.file = self.root / "before.json"
        self.env = dict(PATH=os.environ["PATH"], HOME=tmp.name, GIT_CONFIG_NOSYSTEM="1",
                        GIT_TERMINAL_PROMPT="0")
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Example", "-c", "user.email=test@example.invalid", *args],
            cwd=self.repo, env=self.env, timeout=10)

    def run_check(self, *args, fails=False):
        proc = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.repo,
                              env=self.env, capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, 1 if fails else 0, proc.stderr)
        if not fails:
            return json.loads(proc.stdout)

    def test_private_snapshot_preserves_dirty_work_and_detects_changes(self):
        item = self.repo / "sensitive name.txt"
        item.write_text("original")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        item.write_text("staged")
        self.git("add", ".")
        item.write_text("private work")
        before = self.git("status", "--porcelain")
        snapshot = self.run_check("--save", self.file)["current"]
        self.assertEqual((snapshot["staged"], snapshot["unstaged"]), (1, 1))
        self.assertEqual(self.git("status", "--porcelain"), before)
        self.assertEqual(item.read_text(), "private work")
        self.assertNotIn("sensitive", self.file.read_text())
        self.assertNotIn("private work", self.file.read_text())
        self.assertEqual(self.file.stat().st_mode & 0o077, 0)
        self.assertEqual(self.run_check("--compare", self.file)["changed_fields"], [])
        (self.repo / "new").write_text("draft")
        result = self.run_check("--compare", self.file)
        self.assertIn("untracked", result["changed_fields"])
        self.assertEqual(result["current"]["untracked"], 1)

    def test_unborn_then_detached_commit(self):
        self.assertIsNone(self.run_check("--save", self.file)["current"]["head"])
        self.git("commit", "--allow-empty", "-qm", "first")
        self.git("checkout", "-q", "--detach")
        report = self.run_check("--compare", self.file)
        self.assertIsNone(report["current"]["branch"])
        self.assertEqual(set(report["changed_fields"]), {"head", "branch"})

    def test_refuses_overwrite_and_wrong_worktree(self):
        self.run_check("--save", self.file)
        original = self.file.read_bytes()
        self.repo = self.root / "other"
        self.repo.mkdir()
        self.git("init", "-q")
        self.run_check("--compare", self.file, fails=True)
        self.run_check("--save", self.file, fails=True)
        self.assertEqual(self.file.read_bytes(), original)
