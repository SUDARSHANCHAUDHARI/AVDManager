#!/usr/bin/env python3
# <xbar.title>AVDManager</xbar.title>
# <xbar.version>1.0</xbar.version>
# <xbar.author>Sudarshan</xbar.author>
# <xbar.desc>Menu-bar Android emulator control: boot / cold boot / wipe / kill.</xbar.desc>
# <xbar.dependencies>python3</xbar.dependencies>
"""AVDManager — SwiftBar/xbar plugin. Lists AVDs; actions call avdaction.py. [UNVERIFIED]"""
import os
import re
import sys
import subprocess
from pathlib import Path

HELPER = os.path.join(os.path.dirname(os.path.realpath(__file__)), "avdaction.py")
PY = sys.executable or "/usr/bin/python3"
SDK = Path(os.environ.get("ANDROID_HOME", Path.home() / "Library" / "Android" / "sdk"))
EMU = SDK / "emulator" / "emulator"
# avdmanager's allowed AVD name charset; anything else could inject SwiftBar params (| shell=...).
AVD_NAME = re.compile(r"[A-Za-z0-9._-]+")


def avds():
    try:
        out = subprocess.run([str(EMU), "-list-avds"], capture_output=True, text=True, timeout=15).stdout
        return [l.strip() for l in out.splitlines() if AVD_NAME.fullmatch(l.strip())]
    except (OSError, subprocess.TimeoutExpired):
        return []


def act(label, action, avd):
    print(f"-- {label} | shell={PY} param1={HELPER} param2={action} param3={avd} terminal=false refresh=true")


names = avds()
print("🤖")
print("---")
if not names:
    print("No AVDs (create one in Android Studio)")
for avd in names:
    print(avd)
    act("Boot", "boot", avd)
    act("Cold boot", "coldboot", avd)
    act("Wipe data…", "wipe", avd)
print("---")
print(f"Kill running emulator | shell={PY} param1={HELPER} param2=kill param3=- terminal=false")
print("About AVDManager")
print("-- Version: 1.0")
print("-- Author: Sudarshan Chaudhari")
print("-- Company: SudarshanTechLabs")
print("-- © 2026 SudarshanTechLabs. All rights reserved.")
print("-- sunny.sudarshan@gmail.com | href=mailto:sunny.sudarshan@gmail.com")
print("Refresh | refresh=true")
