# Changelog

## [0.1.0] — 2026-07-27

First release.

- Detects when one AirPod is charging and the other isn't, and posts a native
  notification.
- Polls `system_profiler` every two minutes via a launch agent; judges on twenty minutes
  of history; at most one alert per hour, re-armed when the pair comes back in sync.
- `scripts/install.sh` installs and uninstalls the agent.
- No network access, no elevated privileges, no dependencies.
