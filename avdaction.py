#!/usr/bin/env python3
"""
avdaction.py — AVDManager action helper (SudarshanTechLabs)   [UNVERIFIED — test on your Mac]

Runs one Android emulator action. Wipe asks for confirmation. Stdlib only.

Usage:
  python3 avdaction.py boot|coldboot|kill|wipe <AVD_NAME>
  python3 avdaction.py --about
"""
import os
import re
import sys
import subprocess
from pathlib import Path

SDK = Path(os.environ.get("ANDROID_HOME", Path.home() / "Library" / "Android" / "sdk"))
EMU = SDK / "emulator" / "emulator"
ABOUT = ("\n  AVDManager v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
         "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")
# Same charset avdmanager allows for AVD names.
AVD_NAME = re.compile(r"[A-Za-z0-9._-]+")


def osa(script, arg, **kw):
    # Text goes in as argv, never spliced into the AppleScript source.
    return subprocess.run(["osascript", "-e", "on run argv", "-e", script, "-e", "end run", arg], **kw)


def notify(msg):
    osa('display notification (item 1 of argv) with title "AVDManager"', msg, check=False)


def confirm(q):
    s = ('return button returned of (display dialog (item 1 of argv) with title "AVDManager" '
         'buttons {"Cancel","Wipe"} default button "Cancel" with icon caution)')
    r = osa(s, q, capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip() == "Wipe"


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "--about":
        print(ABOUT); return
    if len(sys.argv) < 3:
        print("usage: avdaction.py boot|coldboot|kill|wipe <AVD_NAME>"); sys.exit(2)
    action, avd = sys.argv[1], sys.argv[2]
    if action != "kill" and not AVD_NAME.fullmatch(avd):
        print(f"invalid AVD name: {avd!r}"); sys.exit(2)
    if action in ("boot", "coldboot"):
        args = [str(EMU), "-avd", avd] + (["-no-snapshot-load"] if action == "coldboot" else [])
        subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
        notify(f"Booting {avd}…")
    elif action == "wipe":
        if not confirm(f"Wipe all data on {avd}?"):
            return
        subprocess.Popen([str(EMU), "-avd", avd, "-wipe-data"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        notify(f"Wiping {avd}…")
    elif action == "kill":
        subprocess.run(["adb", "emu", "kill"], check=False)
        notify("Emulator killed")
    else:
        print(f"unknown action: {action}"); sys.exit(2)


if __name__ == "__main__":
    main()
