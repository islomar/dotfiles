"""Tests for scripts/cloud-backup with a local repository and throwaway files."""
import importlib.machinery
import importlib.util
import os
import pathlib
import shutil
import subprocess
import tempfile
import time
import unittest
from unittest import mock

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "cloud-backup"
JPEG = b"\xff\xd8\xff\xe0" + b"0" * 50


@unittest.skipUnless(shutil.which("restic"), "restic is not installed")
class CloudBackupTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = pathlib.Path(temp.name)
        self.source = self.root / "source"
        files = {
            "letter.txt": b"keep", "notes [2024] $5.txt": b"keep", "report.docx": b"PK\3\4 keep", "voice.m4a": b"x", "song": b"ID3 x", "setup.EXE": b"x", "msgstore-2026-12-25.1.db.crypt15": b"x", "msgstore.db.crypt15": b"keep",
            "piano/book.pdf": b"x", ".terraform/plugin_x5": b"x",
            "photo.JPG": JPEG, "clip.mp4": b"x", "whatsapp.mcrypt1": b"x", "album.zip": b"PK\3\4", "noextension": JPEG, "odd [name] $HOME*.dat": JPEG,
            "store/gocryptfs.conf": b"{}", "store/secret": b"x", "sub/node_modules/a.js": b"x",
        }
        for name, content in files.items():
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        (self.root / "config").write_text(
            f'REPOSITORY="{self.root}/repo"\nSOURCES=("{self.source}")\nEXCLUDES=("{self.source}/piano")\nPASSWORD_COMMAND="echo test-password"\n')

    def run_script(self, *args):
        env = {**os.environ, "CLOUD_BACKUP_CONFIG_DIR": str(self.root), "CLOUD_BACKUP_STATE_DIR": str(self.root / "state"),
               "RESTIC_CACHE_DIR": str(self.root / "cache")}
        return subprocess.run([str(SCRIPT), *args], env=env, capture_output=True, text=True)

    def test_uploads_documents_only(self):
        self.assertEqual(self.run_script("init").returncode, 0)
        result = self.run_script("run")
        self.assertEqual(result.returncode, 0, result.stderr)
        listing = subprocess.run(["restic", "-r", str(self.root / "repo"), "--no-cache", "ls", "latest", "--json"],
                                 env={**os.environ, "RESTIC_PASSWORD": "test-password"}, capture_output=True, text=True, check=True)
        import json
        nodes = [json.loads(line) for line in listing.stdout.splitlines()]
        names = {pathlib.Path(n["path"]).name for n in nodes if n.get("type") == "file"}
        self.assertEqual(names, {"letter.txt", "notes [2024] $5.txt", "report.docx", "msgstore.db.crypt15", "gocryptfs.conf"})

    def test_list_counts_the_files_hidden_by_content(self):
        result = self.run_script("list")
        self.assertIn("4 files  total", result.stdout)
        self.assertIn("not by name: 3 files", result.stdout)

    def test_refuses_an_empty_source(self):
        shutil.rmtree(self.source)
        self.source.mkdir()
        self.assertIn("missing or empty", self.run_script("run").stderr)


class DailyTest(unittest.TestCase):
    """The daily run without a network, with restic and the notifications replaced."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        loader = importlib.machinery.SourceFileLoader("cloud_backup", str(SCRIPT))
        with mock.patch("sys.dont_write_bytecode", True):
            self.script = importlib.util.module_from_spec(importlib.util.spec_from_loader("cloud_backup", loader))
            loader.exec_module(self.script)
        self.script.STATE = pathlib.Path(temp.name)
        self.sent = []
        self.script.notify = self.sent.append
        self.script.restic = mock.Mock(return_value=0)
        self.script.time = mock.Mock(time=time.time, sleep=mock.Mock(), monotonic=mock.Mock(side_effect=range(0, 10**6, 10)))

    def last_success(self, days):
        self.script.mark("last-success")
        then = time.time() - days * 86400
        os.utime(self.script.STATE / "last-success", (then, then))

    def test_daily_alerts_when_a_source_is_missing(self):
        self.script.read_config = mock.Mock(side_effect=SystemExit("cloud-backup: source missing or empty: /x"))
        with mock.patch("sys.argv", ["cloud-backup", "daily"]):
            self.assertEqual(self.script.main(), 1)
        self.assertIn("source missing or empty: /x", self.sent[0])

    def test_waits_for_the_network_and_then_backs_up(self):
        self.script.online = mock.Mock(side_effect=[False, False, True])
        self.assertEqual(self.script.daily([]), 0)
        self.assertEqual(self.script.restic.call_args_list[0].args[0], "backup")
        self.assertEqual(self.sent, [])

    def test_offline_day_is_silent_after_a_recent_backup(self):
        self.script.online = mock.Mock(return_value=False)
        self.last_success(days=1)
        self.assertEqual(self.script.daily([]), 0)
        self.script.restic.assert_not_called()
        self.assertEqual(self.sent, [])

    def test_offline_alerts_after_three_days_without_a_backup(self):
        self.script.online = mock.Mock(return_value=False)
        self.last_success(days=3.1)
        self.assertEqual(self.script.daily([]), 0)
        self.assertIn("No cloud backup for 3 days", self.sent[0])


if __name__ == "__main__":
    unittest.main()
