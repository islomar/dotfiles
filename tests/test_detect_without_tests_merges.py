"""Tests that scripts/detect-commit-without-tests.sh and scripts/detect-push-without-tests.sh let a merge through. They use temporary repositories."""
import os
import pathlib
import subprocess
import tempfile
import unittest

SCRIPTS = pathlib.Path(__file__).parent.parent / "scripts"
COMMIT_SCRIPT = SCRIPTS / "detect-commit-without-tests.sh"
PUSH_SCRIPT = SCRIPTS / "detect-push-without-tests.sh"


class DetectWithoutTestsMergeTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = pathlib.Path(folder.name) / "repo"
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        self.repo.mkdir()
        self.git("init", "--quiet", "--initial-branch=main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test")
        self.commit({"app.ts": "export const a = 1;\n", "app.test.ts": "test\n"})
        self.git("branch", "feature")
        self.commit({"app.ts": "export const a = 2;\n"})
        self.git("update-ref", "refs/remotes/origin/main", "main")
        self.git("checkout", "--quiet", "feature")
        self.commit({"notes.md": "feature\n"})
        self.git("update-ref", "refs/remotes/fork/feature", "feature")

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.repo, env=self.env, check=True, capture_output=True, text=True
        ).stdout.strip()

    def commit(self, files):
        for name, content in files.items():
            (self.repo / name).write_text(content)
        self.git("add", "--all")
        self.git("commit", "--quiet", "--message", "change")

    def run_script(self, script, stdin=""):
        return subprocess.run(
            ["bash", str(script)], cwd=self.repo, env=self.env, input=stdin, capture_output=True, text=True
        )

    def push_line(self):
        return f"refs/heads/feature {self.git('rev-parse', 'feature')} refs/heads/feature {self.git('rev-parse', 'fork/feature')}\n"

    def test_commit_of_a_merge_passes(self):
        self.git("merge", "--no-ff", "--no-commit", "main")
        result = self.run_script(COMMIT_SCRIPT)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_commit_of_untested_source_still_fails(self):
        (self.repo / "app.ts").write_text("export const a = 3;\n")
        self.git("add", "app.ts")
        result = self.run_script(COMMIT_SCRIPT)
        self.assertNotEqual(result.returncode, 0)

    def test_push_of_a_merge_of_commits_already_on_a_remote_passes(self):
        self.git("merge", "--no-ff", "--quiet", "--message", "merge", "main")
        result = self.run_script(PUSH_SCRIPT, self.push_line())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_push_of_untested_source_still_fails(self):
        self.commit({"app.ts": "export const a = 3;\n"})
        result = self.run_script(PUSH_SCRIPT, self.push_line())
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
