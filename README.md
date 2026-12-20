# Oddpod

**One charged AirPod is zero AirPods.**

The case clicks shut, but one AirPod isn't seated. Oddpod checks both batteries on
your Mac every two minutes. With at least ten minutes of readings, it can warn you
when only one appears to be charging.

[![CI](https://github.com/chrisdeweese/oddpod/actions/workflows/ci.yml/badge.svg)](https://github.com/chrisdeweese/oddpod/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Platform: macOS](https://img.shields.io/badge/platform-macOS-lightgrey.svg)
![Python 3](https://img.shields.io/badge/python-3.9%2B-blue.svg)

![macOS notification reading "Chris's AirPods Pro — Right AirPod is NOT charging (67%) — left went 83%→91%"](oddpod.png)

## Install

Pair your AirPods with your Mac. Oddpod needs separate left and right battery levels,
Git and `/usr/bin/python3`. If you're missing the Command Line Tools, run
`xcode-select --install` in Terminal and finish the installation first.

Choose a folder where you can keep Oddpod. The launch agent runs the script
from that location. In Terminal:

```sh
git clone https://github.com/chrisdeweese/oddpod
cd oddpod
./scripts/install.sh
launchctl list | grep com.oddpod.watch
```

Look for `com.oddpod.watch` in the last command's output. Allow notifications from
**Script Editor** in System Settings → Notifications. No pip packages or sudo needed.

**Uninstall:** From the `oddpod` folder, run `./scripts/install.sh --uninstall`. This
unloads the agent and removes its plist and battery history. You can then delete the folder.

## What it does

Every two minutes, a macOS launch agent checks Bluetooth battery levels. Oddpod
compares the oldest and newest readings in a 20-minute window. They must be at least
10 minutes apart. If one bud gains at least 3 percentage points while the other
stays flat or drops and is below 95%, you get a notification naming the bud to check.

Repeat alerts for the same pair have an hour's cooldown. If the warning clears and
the batteries are less than 3 points apart, Oddpod resets the cooldown early.

## Why not just look at the widget

The failure is silent, and the moment you'd catch it is the moment you stopped paying
attention. The case clicks the same either way. Nothing distinguishes "both charging"
from "one charging" unless you go looking — and you only look after it's cost you.

## Tuning

Constants at the top of [`oddpod.py`](oddpod.py). Edit and re-run `./scripts/install.sh`.

| Constant | Default | Meaning |
| --- | --- | --- |
| `WINDOW` | 20 min | How much history is kept |
| `MIN_SPAN` | 10 min | History required before it will judge |
| `RISE` | 3 points | Climb that counts as charging |
| `FULL` | 95% | A bud this high is done, not stuck |
| `COOLDOWN` | 60 min | Repeat alert delay unless the pair resyncs |

Poll interval lives in `scripts/com.oddpod.watch.plist` (`StartInterval`, seconds).

Raise `RISE` or `MIN_SPAN` if you get false alarms; lower them if it's too slow to
notice. AirPods report in coarse steps, so very short windows are unreliable.

## Security model

Deliberately boring, because it runs forever:

- **No network access.** It never opens a socket.
- **No telemetry, no analytics, no account.**
- **No admin privileges.** No helper tool, no privilege escalation, no kernel extension.
  It runs as you, in your login session.
- **Reads one read-only command:** `system_profiler SPBluetoothDataType -json`.
- **Local state:** `~/.oddpod.json` stores device names, timestamped battery readings and alert times.
- **No menu bar icon, no window, no dock item.**

Read the [Python script](oddpod.py) or the [installer](scripts/install.sh).

## Known limits

Oddpod infers charging from battery changes. It can't tell whether a bud is physically
seated. It won't warn if neither battery rises, if the stalled bud reads 95% or more,
or if your Mac doesn't get enough readings.

Requires a device that macOS reports separate left and right batteries for — AirPods and
AirPods Pro. AirPods Max report a single battery and are skipped.

## Troubleshooting

```sh
launchctl list | grep oddpod      # look for com.oddpod.watch
cat /tmp/oddpod.err               # stderr from the agent
python3 oddpod.py                 # run a poll by hand
python3 oddpod.py --selftest      # exercise the detection logic
cat ~/.oddpod.json                # what it has observed so far
```

No notification arriving? Check Script Editor under System Settings → Notifications
first — that's the usual cause. Delete `~/.oddpod.json` to reset history.

## Contributing

If Oddpod saved you from a dead AirPod, a star helps others find it.

Issues and pull requests welcome. `python3 oddpod.py --selftest` must pass; add an
assertion to `selftest()` for any change to the detection logic. Keep it one file with
no dependencies.

## No warranty

Oddpod is provided as is, with no warranty of any kind, and its authors are not liable
for any damages arising from its use — see [LICENSE](LICENSE) for the binding text.

In plain terms: it is a best-effort convenience, not a guarantee. Don't make it the only
thing standing between you and a dead AirPod.

## License

MIT — see [LICENSE](LICENSE). Design principles behind the tool and site are in
[DESIGN.md](DESIGN.md).
