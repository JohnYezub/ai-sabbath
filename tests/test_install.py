"""Offline layout checks. No agent, provider, user settings or real quota."""
from pathlib import Path
import os
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="sabbath test ")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.project = self.home / "example repo"
        self.project.mkdir()

    def install(self, *args):
        return subprocess.run(
            ["/bin/sh", str(ROOT / "install.sh"), *args],
            cwd=self.project, env={"HOME": str(self.home), "PATH": os.defpath},
            capture_output=True, text=True, timeout=10,
        )

    def test_standalone_layouts(self):
        for client, folder in (("codex", ".agents"), ("claude", ".claude")):
            for root, options in ((self.home, ()), (self.project, ("--project",))):
                with self.subTest(client=client, options=options):
                    result = self.install(client, *options)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    skill = root / folder / "skills" / "ai-sabbath"
                    self.assertTrue((skill / "scripts/state.py").is_file())
                    self.assertTrue((skill / "HANDOFF.md").is_file())
                    metadata, body = (skill / "SKILL.md").read_text().split("---\n")[1:3]
                    self.assertIn("name: ai-sabbath\n", metadata)
                    self.assertRegex(metadata, r"description: .+")
                    if client == "claude":
                        self.assertIn("disable-model-invocation: true", metadata)
                    else:
                        policy = (skill / "agents/openai.yaml").read_text()
                        self.assertIn("allow_implicit_invocation: false", policy)
                    links = re.findall(r"\]\((references/[^)]+)\)", body)
                    self.assertTrue(links)
                    for link in links:
                        self.assertTrue((skill / link).is_file(), link)

    def test_reinstall_preserves_local_changes(self):
        self.assertEqual(self.install("claude").returncode, 0)
        entry = self.home / ".claude/skills/ai-sabbath/SKILL.md"
        entry.write_text("my changes")
        self.assertNotEqual(self.install("claude").returncode, 0)
        self.assertEqual(entry.read_text(), "my changes")

    def test_invalid_scope_does_not_install_globally(self):
        self.assertNotEqual(self.install("codex", "--projet").returncode, 0)
        self.assertFalse((self.home / ".agents").exists())
