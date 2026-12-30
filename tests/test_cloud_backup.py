"""Tests for scripts/cloud-backup with a local repository and throwaway files."""
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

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


if __name__ == "__main__":
    unittest.main()
