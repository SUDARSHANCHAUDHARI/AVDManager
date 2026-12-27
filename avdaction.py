#!/usr/bin/env python3
"""
avdaction.py — AVDManager action helper (SudarshanTechLabs)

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
ADB = SDK / "platform-tools" / "adb"
ABOUT = ("\n  AVDManager v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
         "  © 2026 SudarshanTechLabs. MIT License.\n  sunny.sudarshan@gmail.com\n")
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


def adb(*args):
    # a menu bar app does not get the terminal PATH, so use the SDK copy when it is there
    r = subprocess.run([str(ADB) if ADB.exists() else "adb", *args], capture_output=True, text=True, timeout=15)
    return r.returncode, r.stdout


def kill(avd):
    """Kill the emulator running `avd` ("-" = the only running emulator). Returns True on success."""
    try:
        _, out = adb("devices")
        serials = [l.split()[0] for l in out.splitlines() if l.startswith("emulator-")]
        if avd != "-":
            # `emu avd name` prints the AVD name, then "OK"
            serials = [s for s in serials if adb("-s", s, "emu", "avd", "name")[1].split("\n")[0].strip() == avd]
        if not serials:
            notify(f"No running emulator for {avd}" if avd != "-" else "No running emulator"); return False
        if len(serials) > 1:
            notify("More than one emulator running — kill one by name"); return False
        code, _ = adb("-s", serials[0], "emu", "kill")
    except (OSError, subprocess.TimeoutExpired) as e:
        notify(f"adb failed: {e}"); return False
    if code != 0:
        notify(f"Could not kill {serials[0]}"); return False
    notify(f"Killed {avd if avd != '-' else serials[0]}")
    return True


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "--about":
        print(ABOUT); return
    if len(sys.argv) < 3:
        print("usage: avdaction.py boot|coldboot|kill|wipe <AVD_NAME>"); sys.exit(2)
    action, avd = sys.argv[1], sys.argv[2]
    if action != "kill" and not AVD_NAME.fullmatch(avd):
        print(f"invalid AVD name: {avd!r}"); sys.exit(2)
    # menu bar runs with no terminal, so a Popen FileNotFoundError would be invisible
    if action in ("boot", "coldboot", "wipe") and not EMU.exists():
        msg = f"Emulator not found at {EMU}. Set ANDROID_HOME."
        print(msg, file=sys.stderr); notify(msg)
        sys.exit(1)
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
        if not kill(avd):
            sys.exit(1)
    else:
        print(f"unknown action: {action}"); sys.exit(2)


if __name__ == "__main__":
    main()
