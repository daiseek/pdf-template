import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("manage_skill", Path(__file__).with_name("manage_skill.py"))
manager = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manager)


class ManageSkillTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="skill test ")
        self.addCleanup(self.tmp.cleanup)
        self.dest = Path(self.tmp.name) / "skills" / "pdf-production"

    def invoke(self, operation, force=False):
        args = SimpleNamespace(operation=operation, dest=str(self.dest), target=None, force=force)
        with contextlib.redirect_stdout(io.StringIO()):
            manager.run(args)

    def test_install_collision_and_unchanged_update(self):
        self.invoke("install")
        self.assertTrue((self.dest / "SKILL.md").is_file())
        metadata = (self.dest / manager.META).read_text()
        self.invoke("update")
        self.assertEqual(metadata, (self.dest / manager.META).read_text())
        with self.assertRaises(ValueError):
            self.invoke("install")

    def test_modified_and_added_files_are_backed_up(self):
        self.invoke("install")
        (self.dest / "SKILL.md").write_text("custom")
        (self.dest / "personal.txt").write_text("personal")
        with self.assertRaisesRegex(ValueError, "personal.txt"):
            self.invoke("update")
        self.invoke("update", force=True)
        backups = list(self.dest.parent.glob(".pdf-production-backup-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual((backups[0] / "SKILL.md").read_text(), "custom")
        self.assertEqual((backups[0] / "personal.txt").read_text(), "personal")
        self.assertFalse((self.dest / "personal.txt").exists())

    def test_missing_metadata_and_symlink_rejected(self):
        self.dest.parent.mkdir(parents=True)
        self.dest.mkdir()
        with self.assertRaisesRegex(ValueError, "메타데이터"):
            self.invoke("update")
        self.dest.rmdir()
        self.dest.symlink_to(Path(self.tmp.name), target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "심볼릭 링크"):
            self.invoke("install")

    def test_failed_replacement_restores_original(self):
        self.invoke("install")
        (self.dest / "personal.txt").write_text("keep")
        rename = manager.os.rename

        def fail_stage(src, dst):
            if Path(src).parent.name.startswith(".pdf-production-stage-"):
                raise OSError("injected failure")
            return rename(src, dst)

        with patch.object(manager.os, "rename", side_effect=fail_stage):
            with self.assertRaisesRegex(OSError, "injected"):
                self.invoke("update", force=True)
        self.assertEqual((self.dest / "personal.txt").read_text(), "keep")
        self.assertEqual(json.loads((self.dest / manager.META).read_text())["format"], 1)

    def test_shell_entrypoints_and_changed_source_update(self):
        root = Path(self.tmp.name) / "repository"
        root.mkdir()
        shutil.copytree(manager.SOURCE, root / "pdf-production")
        shutil.copytree(manager.ROOT / "scripts", root / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("install.sh", "update.sh"):
            shutil.copy2(manager.ROOT / name, root / name)
        env = dict(os.environ, HOME=self.tmp.name, CODEX_HOME=str(Path(self.tmp.name) / "custom codex"))
        def command(script, *args):
            return subprocess.run([str(root / script), *args], env=env, capture_output=True, text=True)
        self.assertEqual(command("install.sh", "--target", "codex").returncode, 0)
        self.assertEqual(command("install.sh", "--target", "claude").returncode, 0)
        codex = Path(env["CODEX_HOME"]) / "skills/pdf-production"
        claude = Path(self.tmp.name) / ".claude/skills/pdf-production"
        self.assertTrue((codex / "SKILL.md").is_file())
        self.assertTrue((claude / "SKILL.md").is_file())
        skill = root / "pdf-production/SKILL.md"
        skill.write_text(skill.read_text() + "\n배포 갱신 검증\n")
        result = command("update.sh", "--target", "codex")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("배포 갱신 검증", (codex / "SKILL.md").read_text())
        self.assertNotIn("배포 갱신 검증", (claude / "SKILL.md").read_text())
        self.assertNotEqual(command("install.sh").returncode, 0)


if __name__ == "__main__":
    unittest.main()
