#!/usr/bin/env python3
"""Oddpod — notify when one AirPod charges and the other doesn't.

Poll via launchd. Reads Bluetooth battery levels, keeps a short history,
and alerts when one bud climbs while the other sits still.
"""
import json
import os
import subprocess
import sys
import time

STATE = os.path.expanduser("~/.oddpod.json")
WINDOW = 20 * 60      # history kept, seconds
MIN_SPAN = 10 * 60    # need this much history before judging
RISE = 3              # % climb that counts as "charging"
FULL = 95             # a bud this high is done, not stuck
COOLDOWN = 60 * 60    # seconds between repeat alerts


def read_pods():
    """-> {name: (left, right, case)} for every AirPod-ish device, or {}."""
    out = subprocess.run(
        ["system_profiler", "SPBluetoothDataType", "-json"],
        capture_output=True, text=True, timeout=30,
    ).stdout
    pods = {}

    def pct(v):
        return int(v.rstrip("%")) if isinstance(v, str) and v.endswith("%") else None

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if isinstance(v, dict) and "device_batteryLevelLeft" in v:
                    l, r = pct(v.get("device_batteryLevelLeft")), pct(v.get("device_batteryLevelRight"))
                    if l is not None and r is not None:
                        pods[k] = (l, r, pct(v.get("device_batteryLevelCase")))
                else:
                    walk(v)
        elif isinstance(o, list):
            for i in o:
                walk(i)

    walk(json.loads(out) if out else {})
    return pods


def diagnose(history):
    """history: [[ts, left, right], ...] oldest first. -> message or None."""
    if len(history) < 2 or history[-1][0] - history[0][0] < MIN_SPAN:
        return None
    (_, l0, r0), (_, l1, r1) = history[0], history[-1]
    dl, dr = l1 - l0, r1 - r0
    if dl >= RISE and dr <= 0 and r1 < FULL:
        return f"Right AirPod is NOT charging ({r1}%) — left went {l0}%→{l1}%"
    if dr >= RISE and dl <= 0 and l1 < FULL:
        return f"Left AirPod is NOT charging ({l1}%) — right went {r0}%→{r1}%"
    return None


def applescript_str(s):
    """Quote s as an AppleScript string literal. Device names are untrusted."""
    # ponytail: json.dumps escapes " and \ exactly as AppleScript wants.
    # ensure_ascii=False because AppleScript can't read \uXXXX; control chars
    # would still escape that way, so drop them first.
    return json.dumps("".join(c for c in s if c >= " "), ensure_ascii=False)


def notify(title, msg):
    subprocess.run([
        "osascript", "-e",
        f"display notification {applescript_str(msg)} "
        f'with title {applescript_str(title)} sound name "Submarine"',
    ])


def main():
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    now = time.time()
    for name, (l, r, _case) in read_pods().items():
        s = state.setdefault(name, {"history": [], "alerted": 0})
        s["history"] = [h for h in s["history"] if now - h[0] < WINDOW] + [[now, l, r]]
        msg = diagnose(s["history"])
        if msg and now - s["alerted"] > COOLDOWN:
            notify(name, msg)
            s["alerted"] = now
        elif not msg and abs(l - r) < RISE:
            s["alerted"] = 0  # back in sync, re-arm
    json.dump(state, open(STATE, "w"))


def selftest():
    span = MIN_SPAN + 60
    assert diagnose([[0, 40, 40], [span, 55, 40]]).startswith("Right")
    assert diagnose([[0, 40, 40], [span, 40, 55]]).startswith("Left")
    assert diagnose([[0, 40, 40], [span, 55, 56]]) is None      # both charging
    assert diagnose([[0, 40, 98], [span, 55, 98]]) is None      # other one is full
    assert diagnose([[0, 40, 40], [60, 55, 40]]) is None        # not enough history
    assert diagnose([[0, 40, 40], [span, 39, 38]]) is None      # both draining

    # untrusted device names must not break out of the AppleScript literal
    assert applescript_str('Chris’s AirPods — 86%') == '"Chris’s AirPods — 86%"'
    assert applescript_str('a"b') == '"a\\"b"'
    assert applescript_str("a\\b") == '"a\\\\b"'
    assert applescript_str("a\x01\nb") == '"ab"'                # control chars dropped
    assert "\\u" not in applescript_str("→\x07—")          # never \uXXXX
    print("ok")


if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main()
