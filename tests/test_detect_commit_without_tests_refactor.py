"""Tests that scripts/detect-commit-without-tests.sh lets a refactoring through when the commit-msg hook passes it the message. They use temporary repositories."""
import os
import pathlib
import subprocess
import tempfile
import unittest

COMMIT_SCRIPT = pathlib.Path(__file__).parent.parent / "scripts" / "detect-commit-without-tests.sh"


class DetectCommitWithoutTestsRefactorTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = pathlib.Path(folder.name) / "repo"
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        self.repo.mkdir()
        self.git("init", "--quiet", "--initial-branch=main")
        (self.repo / "app.ts").write_text("export const a = 1;\n")
        self.git("add", "app.ts")

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.repo, env=self.env, check=True, capture_output=True, text=True
        ).stdout.strip()

    def run_script_with_message(self, message):
        message_file = self.repo / ".git" / "COMMIT_EDITMSG"
        message_file.write_text(message)
        return subprocess.run(
            ["bash", str(COMMIT_SCRIPT), str(message_file)], cwd=self.repo, env=self.env, capture_output=True, text=True
        )

    def test_refactoring_of_untested_source_passes(self):
        result = self.run_script_with_message("refactor: rename parsed to pageUrl\n\nBody\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_scoped_refactoring_of_untested_source_passes(self):
        result = self.run_script_with_message("refactor(url): rename parsed to pageUrl\n")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_feature_of_untested_source_still_fails(self):
        result = self.run_script_with_message("feat: lowercase the host\n\nrefactor: in the body does not count\n")
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
