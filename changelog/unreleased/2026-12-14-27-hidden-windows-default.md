# Make hidden-by-default the rule for every spawned window

- **Status:** Pending
- **Type:** Change
- **Issue:** [#27](https://github.com/Morgan-WIlkinson98/morgan-wilkinson-ai-skills/issues/27)
- **Branch:** `fix/headless-background-jobs`

## What changed
The "never steal focus" global rule now leads with the general principle: anything an agent runs or leaves behind — commands, scripts, scheduled tasks, daemons, services, installers, dev/test runners — must not surface a window; the only windows allowed are UI the user asked for or must interact with. Hidden-launch mechanisms (`wscript` + `Run …, 0`, PowerShell `-WindowStyle Hidden`, `--headless`, detached processes) are named, and scheduled/recurring jobs must be verified to fire with no visible window.

## Why
A Task Scheduler job on the Windows agent host ran `cmd /c run-agent.cmd` every minute and flashed a console window + focus steal each time. The rule only covered agent-run commands, not jobs left behind or other tools that spawn windows — every unlisted case meant a new popup.
