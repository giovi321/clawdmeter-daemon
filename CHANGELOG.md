# Changelog

## v1.3.0

License change. The daemon itself works as in v1.2.0.

### Changed
- The license is now PolyForm Noncommercial 1.0.0 (#17). Free for personal use,
  hobby projects, learning, research and non-profit organisations; commercial use
  needs a separate license. v1.2.0 and earlier stay under the WTFPL.
- zeroconf 0.154.0 (#15).

### Added
- CI smoke tests.

## v1.2.0

Claude Code prompt status on smalltv-mod 3.4.0 and later. Needs Python 3.11+.

### Changed
- Needs Python 3.11 or later. Python 3.10 reached end of life in October 2026,
  and the current Pillow, zeroconf and pyobjc releases need 3.11.
- The dependencies in `requirements.txt` are pinned to exact versions, and
  Dependabot proposes newer ones once they are two weeks old.

### Added
- Claude Code prompt status on the device. `--install-hooks` adds a
  `UserPromptSubmit` hook and a `Stop` hook to `~/.claude/settings.json`, keeping
  every other setting; `--uninstall-hooks` removes them. The hooks call the daemon on
  `127.0.0.1:8788` (`--activity-port`). The daemon forwards `running` / `done` to
  every device it pushes to, at `POST /api/activity?state=...`, which needs
  smalltv-mod 3.4.0 or later. A device web UI password goes in
  `~/.clawdmeter-daemon.json` as `device_user` / `device_password`.

## v1.1.0

Polling no longer spends an inference request, and a failed poll recovers in seconds
instead of waiting out the interval.

### Changed
- The poller reads `GET https://api.anthropic.com/api/oauth/usage` instead of POSTing
  a `max_tokens: 1` message to `/v1/messages` and reading the rate-limit response
  headers. That POST was a real inference request, so every poll counted against the
  5-hour window it was measuring (visibly so at short intervals). The usage endpoint
  is a plain status query, so polling is free and short intervals are safe. Thanks
  @Piya-Boy (#8).
- **Breaking for firmware that branches on `st`.** The field now carries the session
  limit severity (`normal`, `warning`, `rejected`) rather than the rate-limit header
  status (`allowed`, `allowed_warning`, `rejected`). Use **smalltv-mod 2.13.1+**;
  older builds read `normal` as a warning and light the accent dot permanently.
  `clawdmeter-win` stores `st` without branching on it and is unaffected.
- `utilization` from this endpoint is already 0-100, and `resets_at` is ISO-8601, so
  the percentage and reset-minute conversions changed accordingly. The payload keys
  (`s`/`sr`/`w`/`wr`/`st`/`ok`) are unchanged.

### Fixed
- A failed poll now retries with a fast backoff (5s, 10s, 20s, 40s, capped at 60s and
  never above `--interval`) and resets to the normal interval on the first success.
  Transports only send once a poll has succeeded, so with a long `--interval` a
  first-poll failure at login (autostart racing the network, DNS not up yet) left the
  device on its logo for minutes. A missing or invalid token still waits the full
  interval, since that needs the user. Thanks @eakarin (#7).

## v1.0.2

Keep the tray menu compact when pushing to several devices.

- The menu header no longer lists every full push URL inline (which stretched the
  popover very wide with multiple targets). It now shows a one-line summary with the
  first host trimmed to its IP/hostname plus a `(+N more)` count.
- The full target list moved to the icon's hover tooltip, with hosts trimmed and
  capped at six plus a `(+N more)`.
- Also fixes the header running lines together (e.g. `Connected5h 9%`), since it is
  now a single explicitly-spaced line.

## v1.0.1

Fix the Windows tray silently starting headless (no icon).

- `install.bat` now creates a self-contained `.venv`, installs the dependencies into
  it, and registers autostart to use it. `start-daemon.bat` launches that same
  `.venv` interpreter. Previously the launchers relied on the `py`/`pyw` launcher,
  which can resolve a different Python than the one the deps were installed into (the
  Microsoft Store Python installs to a sandboxed location another launch can't
  import), so `pystray`/`Pillow` failed to import and the daemon fell back to headless
  with no tray icon.
- `uninstall.bat` removes the autostart registry value directly, so it no longer
  depends on a working Python, and points at the `.venv` for cleanup.

## v1.0.0

First cross-platform release. The daemon now runs with full feature parity on
Windows, macOS and Linux, including a tray / menu-bar icon and login autostart on
each.

### Added
- `--install` / `--uninstall` / `--autostart-status`: per-user login autostart, no
  admin, using each OS's native mechanism (Windows `HKCU\...\Run` via `winreg`,
  macOS LaunchAgent plist, Linux XDG `.desktop`). The registered command uses the
  interpreter you install with (windowless `pythonw` on Windows), never a hardcoded
  path.
- Cross-platform tray backend detection: on Linux the daemon checks for a display and
  an AppIndicator/Xlib backend and falls back to headless with a clear message instead
  of crashing; on macOS it registers as a menu-bar accessory (no Dock icon).
- File logging to `~/.clawdmeter-daemon.log`, so a windowless or headless launch is no
  longer silent when something goes wrong.
- POSIX helper scripts `install.sh`, `start-daemon.sh`, `uninstall.sh`. `install.sh`
  creates a self-contained `.venv` with `--system-site-packages`, which sidesteps the
  PEP 668 "externally managed environment" block and still lets a Linux tray see the
  system GTK / AppIndicator bindings.

### Changed
- Windows launchers no longer hardcode `C:\Python314\pythonw.exe` or rely on the
  Microsoft Store `pythonw` alias stub. `start-daemon.bat` uses the windowless `pyw`
  launcher; `install.bat` / `uninstall.bat` pick one interpreter for both dependency
  install and autostart so they cannot diverge, and report if autostart registration
  fails instead of claiming success.
- Autostart replaces the previous Startup-folder shortcut + VBS wrapper chain with the
  registry Run key. `uninstall.bat` still clears the legacy shortcuts.
- README documents install, autostart and tray for all three platforms.

### Notes
- Tray backend on Linux needs system packages (`install.sh` prints the command for
  your distro); GNOME on Wayland also needs the AppIndicator extension. Without a
  backend the daemon runs headless.
- macOS tray needs `pyobjc-framework-Cocoa` (installed automatically via a
  requirements marker).
