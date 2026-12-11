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


if __name__ == "__main__":
    unittest.main()
