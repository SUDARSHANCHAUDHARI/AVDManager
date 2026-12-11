#!/usr/bin/env python3
"""Tests for avdaction.kill with adb mocked. Run: python3 -m unittest test_avdaction"""
import unittest
from unittest import mock

import avdaction

DEVICES = "List of devices attached\nemulator-5554\tdevice\nemulator-5556\tdevice\n\n"
NAMES = {"emulator-5554": "Pixel_7\r\nOK\r\n", "emulator-5556": "Tablet\r\nOK\r\n"}


def fake_adb(devices, kill_code=0):
    calls = []

    def adb(*args):
        calls.append(args)
        if args == ("devices",):
            return 0, devices
        if args[2:] == ("emu", "avd", "name"):
            return 0, NAMES[args[1]]
        if args[2:] == ("emu", "kill"):
            return kill_code, "OK: killing emulator, bye bye\r\n"
        raise AssertionError(args)
    return adb, calls


class KillTest(unittest.TestCase):
    def run_kill(self, avd, devices=DEVICES, kill_code=0):
        adb, calls = fake_adb(devices, kill_code)
        with mock.patch.object(avdaction, "adb", adb), mock.patch.object(avdaction, "notify") as n:
            ok = avdaction.kill(avd)
        kills = [c[1] for c in calls if c[2:] == ("emu", "kill")]
        return ok, kills, n.call_args[0][0]

    def test_kills_named_avd_among_two(self):
        self.assertEqual(self.run_kill("Tablet"), (True, ["emulator-5556"], "Killed Tablet"))

    def test_unknown_avd_kills_nothing(self):
        ok, kills, msg = self.run_kill("Nope")
        self.assertEqual((ok, kills), (False, []))
        self.assertIn("No running emulator", msg)

    def test_dash_with_two_running_refuses(self):
        ok, kills, msg = self.run_kill("-")
        self.assertEqual((ok, kills), (False, []))
        self.assertIn("More than one", msg)

    def test_dash_with_one_running_kills_it(self):
        one = "List of devices attached\nemulator-5554\tdevice\n"
        self.assertEqual(self.run_kill("-", one), (True, ["emulator-5554"], "Killed emulator-5554"))

    def test_failed_kill_is_not_reported_as_success(self):
        ok, kills, msg = self.run_kill("Pixel_7", kill_code=1)
        self.assertEqual((ok, kills), (False, ["emulator-5554"]))
        self.assertIn("Could not kill", msg)


class MissingEmulatorTest(unittest.TestCase):
    def main_with(self, action, emu_exists):
        emu = mock.Mock(exists=lambda: emu_exists, __str__=lambda s: "/sdk/emulator/emulator")
        with mock.patch.object(avdaction, "EMU", emu), \
                mock.patch.object(avdaction.sys, "argv", ["avdaction.py", action, "Pixel_7"]), \
                mock.patch.object(avdaction, "notify") as n, \
                mock.patch.object(avdaction, "confirm", return_value=True) as c, \
                mock.patch.object(avdaction.subprocess, "Popen") as p, \
                mock.patch.object(avdaction.sys, "stderr"):
            try:
                avdaction.main()
                code = 0
            except SystemExit as e:
                code = e.code
        return code, n, c, p

    def test_missing_emulator_notifies_and_exits(self):
        for action in ("boot", "coldboot", "wipe"):
            code, n, c, p = self.main_with(action, False)
            self.assertEqual(code, 1, action)
            self.assertIn("Emulator not found", n.call_args[0][0])
            c.assert_not_called()  # wipe must not ask before failing
            p.assert_not_called()

    def test_boot_runs_emulator_when_present(self):
        code, n, _, p = self.main_with("boot", True)
        self.assertEqual(code, 0)
        self.assertEqual(p.call_args[0][0], ["/sdk/emulator/emulator", "-avd", "Pixel_7"])
        self.assertEqual(n.call_args[0][0], "Booting Pixel_7…")


if __name__ == "__main__":
    unittest.main()
