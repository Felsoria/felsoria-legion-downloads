# Felsoria Legion V1.1 — Launcher V0.5.53

**Official V1.1 release baseline — 23 December 2026:** Repack **1.1**, Launcher **0.5.53**. All development after this baseline belongs to **V1.2**. See the [release history and baseline checksums](CHANGELOG.md).

Download the [Felsoria Launcher package](https://raw.githubusercontent.com/Felsoria/felsoria-legion-downloads/main/Felsoria-Legion-V1.1-Launcher-V0.5.53.zip). Extract it to a writable Windows folder and start `Felsoria-Launcher.exe` from the extracted `Felsoria-Launcher-V0.5.53` folder. Windows and .NET Framework 4.8 are required.

## Updating an existing launcher

Launchers from V0.5.44 onward use the existing update feed: choose **Update → Launcher Update**, then restart the launcher before updating the repack. The original updater payload checks were verified against the available published V0.5.44, V0.5.45, V0.5.46, V0.5.47, V0.5.48, V0.5.49, V0.5.50 and V0.5.52 executables.

**Older launcher limitation:** V0.5.36, V0.5.41 and V0.5.43 use a different internal application identity and reject the current executable in their built-in updater. For these versions, download the current launcher ZIP, extract it to a separate folder, start the new launcher, and use **Browse** to select your existing repack `Start.cmd` and Legion client executable. Keep your existing repack and client folders. This manual launcher upgrade does not require reinstalling the game or repack. If a custom configuration disables the update feed, use the same manual upgrade.

## Installing or updating the repack

- **New installation** — Choose **Downloads → Repack** and **Downloads → Client**. The launcher installs each package in the location you choose and fills in the corresponding executable path.
- **Existing repack or client** — Use **Browse** to select your existing `Start.cmd` or Legion executable. To update an existing repack, stop its servers and database, then select **Update → Update Repack**. The launcher applies the server fixes and localization together.

The [Full launcher package](https://github.com/Felsoria/felsoria-legion-downloads/releases/download/repack-v1.1-localization/Felsoria-Legion-V1.1-Launcher-V0.5.53-Full.zip) includes the unchanged R5 localization data. Extract it and run the launcher from that folder to use the included data.

## What changed in Launcher V0.5.53

V0.5.53 adds detailed diagnostics for **Downloads → Client**:

- A separate persistent log file for each client installation attempt, with a status snapshot every 10 seconds.
- HTTP status and selected response headers, expected/received/written byte counts, elapsed time, the current operation and time since the last data arrived.
- Full exception details, inner exceptions and available WebException/socket error codes.
- An expanded error dialog showing the original error, current operation, received byte count and the actual log file path.
- Logs remain available after temporary installation files are cleaned up.

The download algorithm, download links and 30-second response / 60-second read-write timeouts are unchanged from V0.5.52. Automatic retry or resume has not been added. This release adds evidence for investigating intermittent interruptions; it does not claim that their cause has been fixed.

## Client download log location

The default directory is:

```text
%LOCALAPPDATA%\ProjectFelsoria\Logs\Downloads
```

Paste that path into the Windows File Explorer address bar or the **Win+R** dialog. If that directory cannot be used, the fallback is:

```text
%TEMP%\ProjectFelsoria\Logs\Downloads
```

Files are named `Client-0.5.53-<UTC timestamp>-<unique ID>.log`. Each attempt creates a new file. Timestamps inside the log are UTC. On failure, the launcher displays the actual file path. Send the log for the affected attempt when reporting an interrupted download. If the launcher stalls without an error dialog, the last `HEARTBEAT` entries still show its current operation. No diagnostics are uploaded automatically.

## Preserved V0.5.52 functionality

Outdated official download links are repaired, custom download links are preserved, an older cached launcher can be refreshed without replacing user settings, and **Update Repack** installs the missing `BotTexts-V3.tsv` catalog while preserving existing bot text files.

The repack remains **1.1**. Server executables, SQL updates, localization data and gameplay logic are unchanged by Launcher V0.5.53.
