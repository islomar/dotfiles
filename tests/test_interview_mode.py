"""Tests for scripts/interview-mode. They use temporary files and fake GNOME, audio and Chrome calls."""
import importlib.machinery
import importlib.util
import json
import os
import pathlib
import struct
import tempfile
import threading
import unittest
from unittest import mock

SCRIPT = pathlib.Path(__file__).parent.parent / "scripts/interview-mode"
SLACK = "application.name:Slack"


def load_script():
    loader = importlib.machinery.SourceFileLoader("interview_mode", str(SCRIPT))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader("interview_mode", loader))
    loader.exec_module(module)
    return module


class InterviewModeTest(unittest.TestCase):
    def setUp(self):
        self.script = load_script()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = pathlib.Path(folder.name)
        self.settings = {"Do Not Disturb": True, "GNOME event sounds": True}
        self.mutes = {key: False for key in self.script.MUTED_STREAMS.values()}
        self.broken = set()
        self.enterContext(mock.patch.multiple(
            self.script,
            STATE_FILE=root / "state/state.json",
            RUNTIME_DIR=root / "run",
            LOCK_FILE=root / "run/lock",
            CHROME_FILE=root / "run/chrome.json",
            WAIT_SECONDS=0.2,
            get_setting=self.settings.get,
            set_setting=self.settings.__setitem__,
            saved_mutes=lambda: dict(self.mutes),
            set_mute=self.fake_set_mute,
            chrome_is_running=lambda: False,
        ))

    def fake_set_mute(self, key, mute):
        if key in self.broken:
            raise RuntimeError("broken")
        self.mutes[key] = mute

    def test_on_silences_every_part(self):
        self.assertEqual(self.script.turn_on(), {})
        self.assertFalse(any(self.settings.values()))
        self.assertTrue(all(self.mutes.values()))
        self.assertEqual(self.script.deck_label(), "ON")

    def test_off_restores_what_was_there_before(self):
        self.mutes[SLACK] = True
        self.settings["GNOME event sounds"] = False
        self.script.turn_on()
        self.assertEqual(self.script.turn_off(), {})
        self.assertEqual(self.settings, {"Do Not Disturb": True, "GNOME event sounds": False})
        self.assertEqual([key for key, mute in self.mutes.items() if mute], [SLACK])
        self.assertEqual(self.script.deck_label(), "OFF")

    def test_a_second_on_keeps_the_first_saved_values(self):
        self.script.turn_on()
        self.script.turn_on()
        self.script.turn_off()
        self.assertTrue(all(self.settings.values()))
        self.assertFalse(any(self.mutes.values()))

    def test_off_without_on_changes_nothing(self):
        self.settings["Do Not Disturb"] = False
        self.assertEqual(self.script.turn_off(), {})
        self.assertFalse(self.settings["Do Not Disturb"])

    def test_one_broken_part_does_not_stop_the_rest(self):
        self.broken.add(SLACK)
        self.assertEqual(self.script.turn_on(), {"Slack": "broken"})
        self.assertFalse(self.settings["Do Not Disturb"])
        self.assertTrue(self.mutes["application.name:Firefox"])
        self.assertEqual(self.script.deck_label(), "CHECK")

    def test_a_failed_restore_can_be_tried_again(self):
        self.script.turn_on()
        self.broken.add(SLACK)
        self.assertEqual(self.script.turn_off(), {"Slack": "broken"})
        self.assertEqual(self.script.deck_label(), "CHECK")
        self.broken.clear()
        self.assertEqual(self.script.turn_off(), {})
        self.assertFalse(self.mutes[SLACK])

    def test_deck_shows_check_when_do_not_disturb_is_turned_off_by_hand(self):
        self.script.turn_on()
        self.settings["Do Not Disturb"] = True
        self.assertEqual(self.script.deck_label(), "CHECK")

    def test_deck_shows_check_when_chrome_runs_without_the_extension(self):
        self.script.chrome_is_running = lambda: True
        self.assertIn("Chrome tabs", self.script.turn_on())
        self.assertEqual(self.script.deck_label(), "CHECK")

    def test_deck_shows_wait_during_a_change(self):
        with self.script.open_lock() as lock:
            self.script.fcntl.flock(lock, self.script.fcntl.LOCK_EX)
            self.assertEqual(self.script.deck_label(), "WAIT")

    def icon_after(self, label, current):
        """The icon that update_icon sets, or None when it leaves the key alone."""
        calls = []

        def fake_call(method, signature, *arguments):
            calls.append((method, arguments))
            return f"/copy/{current}"

        with mock.patch.object(self.script, "call_streamcontroller", fake_call):
            self.script.update_icon(label, "Page_4", "1,1")
        icons = [pathlib.Path(arguments[-1]) for method, arguments in calls if method == "SetIcon"]
        self.assertTrue(all(icon.is_file() for icon in icons))
        return icons[0].name if icons else None

    def test_the_bell_is_crossed_out_only_when_the_mode_is_on(self):
        bell, crossed = "bell.solid.png", "bell-slash.solid.png"
        self.assertEqual(self.icon_after("ON", bell), crossed)
        self.assertEqual(self.icon_after("OFF", crossed), bell)
        self.assertEqual(self.icon_after("CHECK", crossed), bell)
        for label, current in (("ON", crossed), ("OFF", bell), ("CHECK", bell), ("WAIT", bell), ("WAIT", crossed)):
            self.assertIsNone(self.icon_after(label, current))

    def test_the_icon_of_another_key_is_left_alone(self):
        self.assertIsNone(self.icon_after("ON", "lock.solid.png"))

    def test_the_calls_are_never_muted(self):
        names = " ".join(self.script.MUTED_STREAMS.values()).lower()
        self.assertNotIn("chrome", names)
        self.assertNotIn("zoom", names)

    def test_stream_key_follows_the_order_of_wireplumber(self):
        key = self.script.stream_key
        self.assertEqual(key({"media.role": "event", "application.name": "Slack"}), "media.role:Notification")
        self.assertEqual(key({"application.id": "a.b", "application.name": "Slack"}), "application.id:a.b")
        self.assertEqual(key({"application.name": "Slack"}), SLACK)
        self.assertIsNone(key({}))

    def test_the_host_sends_each_change_and_writes_down_the_answer(self):
        host_in, chrome_out = os.pipe()
        chrome_in, host_out = os.pipe()
        host = threading.Thread(target=self.script.serve_chrome, args=(host_in, host_out, 0.02))
        host.start()

        def receive():
            size = struct.unpack("=I", os.read(chrome_in, 4))[0]
            return json.loads(os.read(chrome_in, size))

        self.assertEqual(receive(), {"active": False})
        self.script.write_json(self.script.STATE_FILE, {"active": True})
        self.assertEqual(receive(), {"active": True})
        os.write(chrome_out, self.script.encode_message({"applied": True}))
        self.script.chrome_is_running = lambda: True
        self.assertTrue(self.script.wait_until(lambda: self.script.chrome_problem(True) is None, 2))
        self.assertIsNotNone(self.script.chrome_problem(False))

        os.close(chrome_out)
        host.join(2)
        self.assertFalse(host.is_alive())
        self.assertFalse(self.script.CHROME_FILE.exists())
        for descriptor in (host_in, chrome_in, host_out):
            os.close(descriptor)


if __name__ == "__main__":
    unittest.main()
