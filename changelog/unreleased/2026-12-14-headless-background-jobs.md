---
status: Pending
date: 2026-12-14
title: Headless rule for scheduled/background jobs
---

Extended the "never steal focus" global rule: recurring and background jobs
must launch headless (hidden wscript/PowerShell wrappers, `--headless`,
detached) rather than as a bare `cmd /c` or console exe, which flashes a
window and grabs focus on every firing.
