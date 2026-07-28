# Security policy

## Reporting a vulnerability

Report privately via [GitHub Security Advisories](https://github.com/chrisdeweese/oddpod/security/advisories/new)
rather than a public issue. Expect a reply within a week.

## Threat model

Oddpod is a launch agent that runs unattended in your login session, so the surface it
*doesn't* have is the point:

- **No network.** It never opens a socket. There is no update check, no telemetry, no
  remote endpoint.
- **No elevated privileges.** No setuid binary, no privileged helper, no
  `SMJobBless`, no kernel or system extension. It runs as the logged-in user.
- **One external read:** `system_profiler SPBluetoothDataType -json`, a read-only
  system query requiring no special entitlement.
- **One external write:** `osascript -e 'display notification …'` to post the alert.
- **One file:** `~/.oddpod.json` — timestamps and battery percentages, nothing else.

Untrusted input reaches the process in exactly one place: Bluetooth device names, which
come from `system_profiler` and are interpolated into the AppleScript passed to
`osascript`. They are escaped with `json.dumps`, whose output is a valid AppleScript
string literal. A device name is attacker-controlled only by someone who can already
pair a device with your Mac.

## Scope

In scope: anything that lets a non-root local process or a paired Bluetooth device cause
Oddpod to execute unintended code, write outside `~/.oddpod.json`, or escalate
privileges.

Out of scope: missed or spurious notifications. Detection is heuristic by design — see
"Known limits" in the README.
