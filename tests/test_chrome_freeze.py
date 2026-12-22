"""Tests for scripts/chrome-freeze. They build a fake /proc in a temporary folder."""
import importlib.machinery
import importlib.util
import pathlib
import tempfile
import unittest
from unittest import mock

SCRIPT = pathlib.Path(__file__).parent.parent / "scripts/chrome-freeze"
CHROME = "/opt/google/chrome/chrome"


def load_script():
    loader = importlib.machinery.SourceFileLoader("chrome_freeze", str(SCRIPT))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader("chrome_freeze", loader))
    loader.exec_module(module)
    return module


def stat_line(pid, comm, state, utime, stime):
    # Fields 4 to 13 do not matter here; 14 and 15 are utime and stime.
    middle = " ".join(["0"] * 10)
    return f"{pid} ({comm}) {state} {middle} {utime} {stime} 0 0 20 0 1 0 100 1000"


class FakeProc:
    def __init__(self, root):
        self.root = root

    def add(self, pid, args, ticks=0, threads=None, one_string=False):
        folder = self.root / str(pid)
        folder.mkdir(parents=True)
        # Chrome rewrites the command line of its child processes as one string with spaces.
        separator = b" " if one_string else b"\0"
        (folder / "cmdline").write_bytes(separator.join(arg.encode() for arg in args) + b"\0")
        (folder / "status").write_text("Name:\tchrome\nVmRSS:\t  204800 kB\n")
        self.set_ticks(pid, pid, "chrome", "S", ticks)
        (folder / "task" / str(pid) / "wchan").write_text("do_epoll_wait")
        for tid, comm in (threads or {}).items():
            self.set_ticks(pid, tid, comm, "S", 0)
            (folder / "task" / str(tid) / "wchan").write_text("futex_wait_queue")

    def set_ticks(self, pid, tid, comm, state, ticks, wchan=None):
        line = stat_line(tid, comm, state, ticks, 0)
        task = self.root / str(pid) / "task" / str(tid)
        task.mkdir(parents=True, exist_ok=True)
        (task / "stat").write_text(line)
        (task / "comm").write_text(comm + "\n")
        if wchan is not None:
            (task / "wchan").write_text(wchan)
        if tid == pid:
            self.set_process_ticks(pid, ticks, state)

    def set_process_ticks(self, pid, ticks, state="S"):
        """/proc/<pid>/stat counts the time of all threads together."""
        (self.root / str(pid) / "stat").write_text(stat_line(pid, "chrome", state, ticks, 0))


class ParseTest(unittest.TestCase):
    def setUp(self):
        self.script = load_script()

    def test_stat_with_spaces_and_brackets_in_the_name(self):
        self.assertEqual(self.script.parse_stat(stat_line(7, "a (b) c", "R", 120, 30)), ("a (b) c", "R", 150))

    def test_kind_of_each_chrome_process(self):
        kind = self.script.process_kind
        self.assertEqual(kind([CHROME]), "browser")
        self.assertEqual(kind([CHROME, "--type=gpu-process"]), "gpu")
        self.assertEqual(kind([CHROME, "--type=renderer", "--lang=en-US"]), "tab")
        self.assertEqual(kind([CHROME, "--type=renderer", "--extension-process"]), "extension")
        self.assertEqual(kind([CHROME, "--type=utility", "--utility-sub-type=network.mojom.NetworkService"]), "network")
        self.assertEqual(kind([CHROME, "--type=zygote"]), "zygote")

    def test_cpu_percent_from_two_readings(self):
        self.assertEqual(self.script.cpu_percent(1000, 1190, 2.0), 95)


class NotifyTest(unittest.TestCase):
    def test_notify_send_gets_no_inherited_input_or_output(self):
        # AppArmor's notify-send profile refuses the pipes that the Stream Deck key passes on.
        script = load_script()
        with mock.patch.object(script.subprocess, "run") as run:
            script.notify("/tmp/snapshot.txt")
        kwargs = run.call_args.kwargs
        for stream in ("stdin", "stdout", "stderr"):
            self.assertIs(kwargs[stream], script.subprocess.DEVNULL)


class ProcessesTest(unittest.TestCase):
    def setUp(self):
        self.script = load_script()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.proc = FakeProc(pathlib.Path(folder.name))
        self.enterContext(mock.patch.object(self.script, "PROC", self.proc.root))
        self.enterContext(mock.patch.object(self.script, "NOT_CHROME", set()))
        self.proc.add(100, [CHROME], ticks=1000, threads={101: "Chrome_IOThread"})
        self.proc.add(200, [CHROME, "--type=gpu-process"], ticks=500, one_string=True)
        self.proc.add(300, [CHROME, "--type=renderer"], ticks=50)
        self.proc.add(400, [CHROME, "--type=renderer"], ticks=70)
        self.proc.add(900, ["/usr/bin/zsh"], ticks=5)

    def test_finds_only_chrome_processes(self):
        found = self.script.chrome_processes()
        self.assertEqual(sorted(found), [100, 200, 300, 400])
        self.assertEqual(found[300].kind, "tab")
        self.assertEqual(found[200].kind, "gpu")

    def test_a_process_id_that_ends_and_returns_as_chrome_is_found(self):
        self.script.chrome_processes()
        (self.proc.root / "900" / "cmdline").unlink()
        (self.proc.root / "900").rename(self.proc.root / "gone")
        self.script.chrome_processes()
        self.proc.add(900, [CHROME, "--type=renderer"])
        self.assertIn(900, self.script.chrome_processes())

    def test_threads_of_a_process_that_ended_are_empty(self):
        self.assertEqual(self.script.threads(12345), {})

    def test_a_failed_snapshot_is_logged_and_notified(self):
        errors = self.proc.root / "errors.log"
        with mock.patch.multiple(self.script, ERRORS_LOG=errors, notify=mock.DEFAULT,
                                 snapshot=mock.Mock(side_effect=RuntimeError("boom"))) as fakes:
            self.assertEqual(self.script.main(["chrome-freeze-snapshot"]), 1)
        self.assertIn("RuntimeError: boom", errors.read_text())
        fakes["notify"].assert_called_once()

    def test_journal_line_keeps_only_the_window_title_of_streamcontroller(self):
        line = ("2026-12-21T16:55:13+01:00 host app.desktop[9]: 2026-12-21 16:55:13.679 | DEBUG | src.api:ForegroundWindow:634"
                " - DBus API: ForegroundWindow changed to WindowInfo(name='Following — Bluesky', wm_class='google-chrome')")
        self.assertEqual(self.script.short_journal_line(line),
                         "2026-12-21T16:55:13 focus: Following — Bluesky (google-chrome)")
        self.assertEqual(self.script.short_journal_line("2026-12-21T16:55:13+01:00 host gnome-shell[1]: Buggy client"),
                         "2026-12-21T16:55:13 gnome-shell[1]: Buggy client")

    def test_journal_message_without_a_time_stays_as_it_is(self):
        self.assertEqual(self.script.short_journal_line("-- No entries --"), "-- No entries --")

    def test_last_focused_windows_come_from_the_streamcontroller_log(self):
        log = self.proc.root / "logs.log"
        focus = ("2026-12-22 10:56:0{} | DEBUG    | src.api:ForegroundWindow:634 - DBus API: ForegroundWindow changed to "
                 "WindowInfo(name='Window {}', wm_class='app')")
        log.write_text("\n".join([focus.format(n, n) if n != 2 else "2026-12-22 10:56:02 | INFO | other" for n in range(5)]))
        with mock.patch.object(self.script, "STREAMCONTROLLER_LOG", log):
            self.assertEqual(self.script.focused_windows(), [
                "2026-12-22T10:56:01 focus: Window 1 (app)",
                "2026-12-22T10:56:03 focus: Window 3 (app)",
                "2026-12-22T10:56:04 focus: Window 4 (app)",
            ])
        with mock.patch.object(self.script, "STREAMCONTROLLER_LOG", self.proc.root / "missing.log"):
            self.assertEqual(self.script.focused_windows(), ["(no StreamController log)"])

    def test_log_line_always_shows_browser_and_gpu_and_only_busy_tabs(self):
        before = self.script.chrome_processes()
        self.proc.set_ticks(100, 100, "chrome", "S", 1010)
        self.proc.set_ticks(300, 300, "chrome", "R", 240)
        self.proc.set_ticks(400, 400, "chrome", "S", 72)
        after = self.script.chrome_processes()
        line = self.script.usage_line(before, after, 2.0)
        self.assertEqual(line, "browser=5% gpu=0% tab:300=95%")

    def test_snapshot_shows_threads_of_browser_gpu_and_busiest_tab(self):
        def busy_second(seconds):
            self.proc.set_ticks(100, 100, "chrome", "S", 1000, wchan="futex_wait_queue")
            self.proc.set_ticks(100, 101, "Chrome_IOThread", "R", 80, wchan="0")
            self.proc.set_process_ticks(100, 1080)
            self.proc.set_ticks(400, 400, "chrome", "R", 168)
        report = self.script.snapshot_report(sample=busy_second)
        self.assertIn("tab:400 98%", report)
        self.assertIn("browser:100 80%", report)
        self.assertRegex(report, r"101\s+Chrome_IOThread\s+R\s+80%")
        self.assertRegex(report, r"100\s+chrome\s+S\s+0%\s+futex_wait_queue")
        self.assertNotIn("tab:300", report.split("Threads")[1])


if __name__ == "__main__":
    unittest.main()
