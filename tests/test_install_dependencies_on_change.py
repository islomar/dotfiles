"""Tests for scripts/install-dependencies-on-change.sh. They use temporary repositories and fake npm and uv commands."""
import os
import pathlib
import subprocess
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).parent.parent / "scripts/install-dependencies-on-change.sh"
FAKE_COMMAND = '#!/bin/bash\necho "$(basename "$0") $*" >> "$CALLS_FILE"\n'


class InstallDependenciesOnChangeTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = pathlib.Path(folder.name)
        self.repo = root / "repo"
        self.calls = root / "calls.txt"
        fake_bin = root / "bin"
        fake_bin.mkdir()
        for name in ("npm", "yarn", "uv"):
            command = fake_bin / name
            command.write_text(FAKE_COMMAND)
            command.chmod(0o755)
        self.env = {
            **os.environ,
            "PATH": f"{fake_bin}:{os.environ['PATH']}",
            "CALLS_FILE": str(self.calls),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        self.repo.mkdir()
        self.git("init", "--quiet", "--initial-branch=main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test")
        self.commit({"README.md": "test\n"})

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, env=self.env, check=True, capture_output=True)

    def commit(self, files):
        for name, content in files.items():
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        self.git("add", "--all")
        self.git("commit", "--quiet", "--message", "change")

    def run_script(self):
        result = subprocess.run(
            ["bash", str(SCRIPT), "HEAD~1"], cwd=self.repo, env=self.env, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def recorded_calls(self):
        return self.calls.read_text().splitlines() if self.calls.exists() else []

    def change_lockfiles(self):
        self.commit({
            "package.json": "{}\n",
            "package-lock.json": "{}\n",
            "pyproject.toml": "[project]\nname = 'x'\n",
            "uv.lock": "version = 1\n",
        })

    def test_installs_on_the_host_in_a_repository_without_a_sandbox(self):
        self.change_lockfiles()

        self.run_script()

        self.assertIn("npm install", self.recorded_calls())
        self.assertIn("uv sync --locked", self.recorded_calls())

    def test_installs_nothing_on_the_host_in_a_repository_with_a_sandbox(self):
        self.commit({".devcontainer/run": "#!/bin/bash\n"})
        self.change_lockfiles()

        output = self.run_script()

        self.assertEqual(self.recorded_calls(), [])
        self.assertIn(".devcontainer/run", output)

    def test_installs_nothing_on_the_host_in_a_worktree_of_a_repository_with_a_sandbox(self):
        self.commit({".devcontainer/run": "#!/bin/bash\n"})
        self.change_lockfiles()
        worktree = self.repo.parent / "worktree"
        self.git("worktree", "add", "--quiet", str(worktree), "HEAD")
        self.repo = worktree

        self.run_script()

        self.assertEqual(self.recorded_calls(), [])


if __name__ == "__main__":
    unittest.main()
