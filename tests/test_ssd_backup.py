"""Tests for scripts/ssd-backup, on throwaway data in /dev/shm (a real mount point)."""
import os
import pathlib
import shutil
import subprocess
import tempfile
import time
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "ssd-backup"


@unittest.skipUnless(shutil.which("restic"), "restic is not installed")
class SsdBackupTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir="/dev/shm")
        self.addCleanup(temp.cleanup)
        self.root = pathlib.Path(temp.name)
        self.source = self.root / "source"
        (self.source / "node_modules").mkdir(parents=True)
        (self.source / "keep.txt").write_text("keep")
        (self.source / "node_modules" / "skip.txt").write_text("skip")
        (self.root / "excludes").write_text("node_modules\n")
        self.configure(drive="/dev/shm")
        # A fake notify-send records the notifications instead of showing them.
        self.notifications = self.root / "notifications"
        fake = self.root / "bin" / "notify-send"
        fake.parent.mkdir()
        fake.write_text(f'#!/bin/sh\necho "$@" >> "{self.notifications}"\n')
        fake.chmod(0o755)

    def configure(self, drive):
        (self.root / "config").write_text(
            f'DRIVE="{drive}"\nREPOSITORY="{self.root}/repo"\n'
            f'SOURCES=("{self.source}")\nPASSWORD_COMMAND="echo test-password"\n'
        )

    def run_script(self, *args, wait="0"):
        env = {**os.environ, "SSD_BACKUP_WAIT_SECONDS": wait, "SSD_BACKUP_CONFIG_DIR": str(self.root), "RESTIC_CACHE_DIR": str(self.root / "cache"),
               "SSD_BACKUP_STATE_DIR": str(self.root / "state"), "PATH": f"{self.root}/bin:{os.environ['PATH']}"}
        return subprocess.run([str(SCRIPT), *args], env=env, capture_output=True, text=True)

    def test_backs_up_the_source_without_the_excluded_folders(self):
        self.assertEqual(self.run_script("init").returncode, 0)
        result = self.run_script("run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.run_script("check").returncode, 0)
        subprocess.run(
            ["restic", "-r", str(self.root / "repo"), "--no-cache", "restore", "latest", "--target", str(self.root / "out")],
            env={**os.environ, "RESTIC_PASSWORD": "test-password"}, check=True, capture_output=True,
        )
        restored = pathlib.Path(f"{self.root}/out{self.source}")
        self.assertEqual((restored / "keep.txt").read_text(), "keep")
        self.assertFalse((restored / "node_modules").exists())

    def test_refuses_to_run_when_the_drive_is_not_mounted(self):
        self.configure(drive=self.root)
        result = self.run_script("init")
        self.assertEqual(result.returncode, 1)
        self.assertIn("not mounted", result.stderr)
        self.assertFalse((self.root / "repo").exists())

    def test_refuses_to_back_up_an_empty_source(self):
        self.run_script("init")
        shutil.rmtree(self.source)
        self.source.mkdir()
        self.assertIn("missing or empty", self.run_script("run").stderr)

    def test_daily_saves_a_snapshot_and_checks_it_without_alerts(self):
        self.run_script("init")
        result = self.run_script("daily")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.root / "state" / "last-success").exists())
        self.assertTrue((self.root / "state" / "last-check").exists())
        self.assertFalse(self.notifications.exists())

    def test_daily_alerts_when_the_backup_fails(self):
        result = self.run_script("daily")
        self.assertEqual(result.returncode, 1)
        self.assertIn("backup failed", self.notifications.read_text())

    def test_daily_alerts_about_a_missing_drive_only_after_some_days(self):
        self.configure(drive=self.root)
        state = self.root / "state"
        state.mkdir()
        (state / "last-success").write_text(str(int(time.time()) - 86400))
        self.assertEqual(self.run_script("daily").returncode, 0)
        self.assertFalse(self.notifications.exists())
        (state / "last-success").write_text(str(int(time.time()) - 4 * 86400))
        self.assertEqual(self.run_script("daily").returncode, 0)
        self.assertIn("Connect the SSD", self.notifications.read_text())

    def test_daily_waits_for_a_drive_that_mounts_late(self):
        self.run_script("init")
        # This fake mountpoint reports the drive as missing the first two times.
        fake = self.root / "bin" / "mountpoint"
        fake.write_text(f'#!/bin/sh\necho x >> "{self.root}/calls"\n[ "$(wc -l < "{self.root}/calls")" -gt 2 ]\n')
        fake.chmod(0o755)
        result = self.run_script("daily", wait="30")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((self.root / "state" / "last-success").exists())


if __name__ == "__main__":
    unittest.main()
