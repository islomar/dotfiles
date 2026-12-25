"""check-markdown.sh skips Vale for the verbatim session exports in claude-sessions/."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check-markdown.sh"
SESSION = "claude-sessions/my project/session.md"
NOTE = "notes/my note.md"


class CheckMarkdownTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.repo = root / "repo"
        self.repo.mkdir()
        self.log = root / "calls.log"
        self.log.touch()
        tools = root / "bin"
        tools.mkdir()
        for tool in ("rumdl", "vale"):
            stub = tools / tool
            stub.write_text(
                f'#!/bin/bash\nfor argument in "$@"; do printf "{tool}:%s\\n" "$argument"; done >> "$CALLS_LOG"\n'
            )
            stub.chmod(0o755)
        inherited = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env = {**inherited, "PATH": f"{tools}:{os.environ['PATH']}", "CALLS_LOG": str(self.log)}
        self.run_in_repo("git", "init", "-q")

    def run_in_repo(self, *command):
        return subprocess.run(command, cwd=self.repo, env=self.env, check=True, capture_output=True, text=True)

    def stage(self, *names):
        for name in names:
            path = self.repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# Title\n")
            self.run_in_repo("git", "add", "--", name)

    def calls(self):
        return self.log.read_text().splitlines()

    def test_vale_checks_staged_notes_but_not_session_exports(self):
        self.stage(NOTE, SESSION)
        self.run_in_repo("bash", str(SCRIPT), "--staged")
        self.assertIn(f"vale:{NOTE}", self.calls())
        self.assertNotIn(f"vale:{SESSION}", self.calls())

    def test_vale_does_not_run_when_only_session_exports_are_staged(self):
        self.stage(SESSION)
        self.run_in_repo("bash", str(SCRIPT), "--staged")
        self.assertEqual([], [call for call in self.calls() if call.startswith("vale:")])

    def test_vale_skips_session_exports_given_as_paths(self):
        self.stage(NOTE, SESSION)
        self.run_in_repo("bash", str(SCRIPT), NOTE, SESSION)
        self.assertIn(f"vale:{NOTE}", self.calls())
        self.assertNotIn(f"vale:{SESSION}", self.calls())

    def test_rumdl_still_receives_session_exports(self):
        self.stage(SESSION)
        self.run_in_repo("bash", str(SCRIPT), "--staged")
        self.assertIn(f"rumdl:{SESSION}", self.calls())


if __name__ == "__main__":
    unittest.main()
