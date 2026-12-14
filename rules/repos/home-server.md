---
description: "Rules for the home-server repo — apply when the working directory is /Users/morganwilkinson/Development/home-server"
trigger: model_decision
---

# home-server — repo context

Repo-specific operational context moved here from the repo's former
AGENTS.md and `.devin/rules/REPOSITORY_RULES.md` (both removed).
Docker-based home automation server with nginx reverse proxy.

## Agent operating rules

- **Never steal focus on the user's machine** — do not run commands that
  open browser windows or GUI apps: no `devin auth login`, no `open`,
  no `osascript … activate`, no auth/login flows that pop Chrome.
  Several `devin` subcommands open a login page when credentials are
  invalid — prefer programmatic checks (`devin acp` + `authenticate`
  with `meta.api_key`, HTTP API calls) over interactive CLI commands.
  If a browser step is genuinely required, print the URL and ask the
  user to open it themselves.

## PR requirements

- PR targets `main` — never `dev`; draft state; assignee + reviewer =
  repository owner/user.
- PR body must include a **"How to use / test"** section — numbered
  steps a reviewer can run to verify the change (docker commands, curl
  checks, expected output), written for someone with zero context.
- This repo has no Pages preview site — do not post placeholder preview
  links. Verification steps belong in "How to use / test" instead.
- Create a final backup after user confirmation when finishing work.
- After any `docker compose up -d`, `nginx.conf` change, or container
  recreation, run `DEPLOYMENT-CHECKLIST.md` — "Up" in `docker compose
  ps` only proves a process exists; the checklist proves nginx routes,
  `.local` names resolve, and the tunnel reaches it.

## Package & dependency security

Never install, upgrade, or add a dependency without completing the
vetting checklist in `PACKAGE-SECURITY.md` — covers Python packages
*and* Docker images in `docker-compose.yml` (an image pull is a
dependency install too). Pin exact versions (`pkg==x.y.z`, image
tag/digest — never `:latest`). Re-pulling already-pinned images or
reinstalling an already-vetted requirements.txt does not need
re-vetting.

## Data safety — deletes (CRITICAL)

Shared rule across the morganwilkinson.com app family (site,
Automated-Novel-Scraper, 3d-printer-workshop, home-server). Any delete
of user data — a UI action, a script or migration, or an agent-run
command — must guarantee no important data is lost:

- **Say exactly what will be deleted and get explicit approval first**
  — which records, how many, and side effects like orphaned
  references. UI confirm dialogs must describe what is actually
  removed; never claim related records are deleted when they aren't.
- **Compound create-then-delete operations must be atomic or strictly
  ordered.** When an action creates a replacement and removes the
  original (convert, migrate, move), the delete must never run unless
  the create succeeded — use a transaction/batch where the store
  supports one, or gate the delete on the write's success. A failed
  operation leaves the original data untouched.
- **Check dependents before deleting** a record other data references —
  preserve what the references need (snapshot metadata, keep ids,
  migrate references) or block the delete.
- **Prefer recoverable deletes** — soft-delete/archive flags, backups,
  export-before-migration — wherever practical.

## Normalized URLs (CRITICAL)

All services MUST be accessible via normalized local domain names, NOT
localhost:port URLs.

### Current mappings (hosts file)

- `portainer.local` → Portainer management UI
- `homeassistant.local` → Home Assistant
- `apprise.local` → Apprise notification service
- `changedetection.local` → ChangeDetection monitoring service
- `glance.local` → Glance personal dashboard
- `syncthing.local` → Syncthing file synchronization

### Implementation requirements

- Services should NOT expose external ports (no `ports:` mapping in
  docker-compose.yml)
- All services accessible only through the nginx reverse proxy
- nginx.conf must have upstream configuration and server blocks for
  each service
- Each service's normalized URL must work reliably before considering
  changes complete
- Home Assistant is proxy-only — the temporary `8123:8123` mapping was
  removed 2026-10-11; if a direct port is needed for emergency access,
  re-add it temporarily and remove it after

### Public URLs (Cloudflare Tunnel — remote access)

All services are also reachable via the `home-server` Cloudflare Tunnel.
`cloudflared` runs on the host as LaunchAgent
`com.morganwilkinson.cloudflared` (auto-start on login, restart on
crash). Each public subdomain routes to nginx on :80 with the Host
header rewritten to the `.local` name. **All subdomains sit behind
Cloudflare Access** (email OTP + required MFA; allowlist = owner email
only).

| Public URL (production) | Rewrites Host to | Service |
|---|---|---|
| glance.morganwilkinson.com | glance.local | Glance dashboard |
| portainer.morganwilkinson.com | portainer.local | Portainer |
| ha.morganwilkinson.com | homeassistant.local | Home Assistant |
| apprise.morganwilkinson.com | apprise.local | Apprise |
| changedetection.morganwilkinson.com | changedetection.local | ChangeDetection |
| syncthing.morganwilkinson.com | syncthing.local | Syncthing |

- `workshop.morganwilkinson.com` is NOT in this table — the 3D Printer
  Workshop is hosted on Cloudflare Pages (deploys from the workshop
  repo on `main` merge) with pending-prints supplied by the
  `bambu-poller` Cloudflare Worker. The local `3d-workshop` container
  and Mac-side print tracker were retired 2026-09-29.
- `price-api.morganwilkinson.com` is NOT in this table — the Price
  Monitor moved to Firestore + the `price-poller` Cloudflare Worker on
  2026-09-29; the `price-fetch`/`postgres` containers and
  `price-api.local` route were retired at the same time.
- Tunnel ID + connector token: `~/.cloudflared/` on the host (never
  commit)
- Ingress config managed via Cloudflare API
  (`cfd_tunnel/{id}/configurations`); DNS CNAMEs point to
  `<tunnel-id>.cfargotunnel.com`
- Adding a service = nginx upstream + server block + tunnel ingress
  rule + DNS CNAME + Access app

## Home Assistant backup/restore policy

**CRITICAL:** before making any changes that could affect Home
Assistant configuration or storage, ALWAYS create a backup.

When to back up: before clearing/modifying
`homeassistant-config/.storage`; before modifying
`homeassistant-config/configuration.yaml` http settings; before
recreating the homeassistant container; before any docker-compose
down/up operations; before any configuration changes that could reset
the system.

### Emergency storage clearance protocol (MANDATORY)

If you must clear the entire `.storage` directory:

1. **PAUSE immediately** and inform the user of the issue
2. **Wait for user confirmation** that they have accessed Home
   Assistant UI at `http://homeassistant.local`, created a manual
   backup through Settings → System → Backup → "Create Backup", named
   it appropriately, and confirmed it completed
3. **Only proceed** after user has confirmed manual backup creation
4. **Then create your automated backup** as per the standard process
5. **Document the emergency situation** and why clearance was necessary
6. **Attempt to restore** immediately after clearance to verify backup
   integrity

### Backup process — automated

1. `docker-compose stop homeassistant`
2. `cp -r homeassistant-config homeassistant-config-backup-YYYYMMDD-HHMMSS`
3. Also create a UI backup (Settings → System → Backup) if accessible
4. Write `backup-info.txt` in the backup dir with creation time + reason

### Manual UI backup (for user reference)

`http://homeassistant.local` (or `https://ha.morganwilkinson.com`
remotely) → Settings → System → Backup → "Create Backup" → name
descriptively → Full backup → Create; download for safekeeping if
desired.

### Emergency access methods

- Direct port: re-add `ports: "8123:8123"` to the homeassistant service
  temporarily → `http://localhost:8123` (removed from default compose
  2026-10-11)
- Container shell: `docker exec -it homeassistant /bin/sh`
- Volume inspection for config files
- SQLite tools for `home-assistant_v2.db`

### Key locations

- Credentials/tokens: `/config/.storage/auth`
- Core data: `/config/home-assistant_v2.db`
- UI backups: `/config/backups/`
- Main settings: `/config/configuration.yaml`

### Restore process

1. `docker-compose stop homeassistant`
2. `rm -rf homeassistant-config && cp -r homeassistant-config-backup-YYYYMMDD-HHMMSS homeassistant-config`
3. Or UI: Settings → System → Backup → select → Restore
4. `docker-compose up -d homeassistant`
5. Verify access and functionality; test critical automations and
   integrations

Backed up: all user accounts/credentials, automations/scripts, device
configs/integrations, custom entities/sensors, scenes/themes, Lovelace
dashboards, all custom configs, history/statistics, auth tokens and
refresh tokens.

Storage cleanup: NEVER clear the entire `.storage` directory without
the emergency protocol; clear only specific problematic files; always
restore from backup after clearing; test restore before destructive
operations; document what was cleared and why.

Documentation maintenance: if backup/restore processes fail or docs go
stale, research current best practices (home-assistant.io docs,
community forum, GitHub issues), find the latest solution, update the
docs, test before using on critical data, note the update date.

Pre-change checklist: recent backup exists and contains critical
configs; restore process tested; user notified of potential
interruption; change is necessary and can't be done via UI; if storage
clearance needed, user has created a manual UI backup.

Post-change verification: all services running; normalized URLs
accessible; user accounts intact; automations functioning; integrations
connected; no data loss; backup/restore docs current.

## Centralized storage & backup system

- **Syncthing**: peer-to-peer file sync across computers
  (Web UI `http://syncthing.local`; default password CHANGE
  IMMEDIATELY; shared folder `./shared-storage/`)
- **Shared storage**: `./shared-storage/` (mounted in containers);
  **backups**: `./backups/` (automated daily backups)
- Automated backups: `backup-script.bat` (Windows) or
  `backup-script.sh` (Linux/Mac) — Docker volumes + shared storage,
  7-day retention
- The PostgreSQL container and Price Fetch Service were retired
  2026-09-29 (the only DB, `price_monitor`, moved to Firestore; the
  `postgres_data` volume was removed 2026-10-11 after verifying empty)

### Standby machine rule

Two computers may keep copies of the stack as **synced standbys of each
other** — either machine can be the active one (see STANDBY.md):

- **Only one machine runs `docker compose up` at a time** — two live
  instances diverge Home Assistant's DB, double ChangeDetection checks
  and Discord alerts, and make `.local` names flip-flop between hosts.
- Standby state comes from Syncthing (`shared-storage/`,
  `homeassistant-config/`) plus `tools/standby-sync.sh` exports into
  `shared-storage/standby-sync/` — never commit that directory (it
  holds `.env` and volume dumps).
- The `syncthing_config`/`syncthing_data` volumes are per-machine and
  must never be synced or exported.

### Adding new applications

1. Prefer cloud hosting (Pages/Firestore) when the app shouldn't depend
   on this Mac being on; otherwise pick a datastore that fits — there
   is no shared database server anymore
2. Mount shared-storage for file storage
3. Add nginx configuration for normalized URL
4. Update hosts file on all computers
5. Include in backup script if using persistent volumes

Pre-change checklist for storage changes: recent backup; Syncthing
syncing; shared storage mounted; env vars configured; backup script
covers new locations.

## Service-specific rules

### Home Assistant

- Never clear `.storage` without backup + user confirmation
- HTTP integration must be configured through UI, not YAML
- Config changes require port mapping for initial setup, then removal
- Runtime data (`homeassistant-config/`) is excluded from git for
  security and size reasons
- Use Home Assistant UI backups for configuration preservation
- **After every Home Assistant image update** (`docker-compose pull`):
  re-run `./tools/patch-ring-cocoa.sh --restart`. The
  `cocoa_doorbell_v4` capability patch lives in the container layer —
  without it the Ring ding/motion `event.*` entities disappear and
  those alerts silently stop.
- Back up both docker-compose.yml and nginx.conf before network changes

### Monitoring & alerting (see ALERTING.md)

- `monitor_services.py` must run via LaunchAgent
  `com.morganwilkinson.service-monitor`, not ad-hoc
- Apprise notifications go through the `apprise` stateful config key;
  the Discord webhook URL is a secret — never commit it
- HA alerts use `rest_command.apprise_notify` →
  `http://apprise:8000/notify/apprise`
- `monitor_services.log/.err/.lock` are runtime files, stay gitignored

### Nginx configuration

- All server blocks must include `client_max_body_size: 50M`
- WebSocket support required for Home Assistant, Portainer, Apprise,
  ChangeDetection, and Syncthing
- Upstream configurations must match container names
- No trailing slashes in proxy_pass URLs
- Glance does not require WebSocket support

### Glance

- Config in Docker volume `glance-config`; no external port mapping;
  custom dashboard config requires YAML editing in the volume

### Syncthing

- Config in `syncthing-config` volume; data in `syncthing-data`; uses
  PUID/PGID env vars; WebSocket support required; no external port
  mapping

### Docker Compose

- Env vars must use `KEY=VALUE` format, not `KEY: VALUE`
- Health checks required for services that need startup time
- Network shared across all services; volumes should be bind mounts

## Testing & deployment

Before any PR completion: all normalized URLs accessible
(portainer.local, homeassistant.local, apprise.local,
changedetection.local, glance.local, syncthing.local); nginx proxy
functioning; all services running (`docker-compose ps`); no reverse
proxy errors in logs; Home Assistant accessible without IP ban errors;
WebSocket connections work for HA/Portainer/Apprise/ChangeDetection/
Syncthing.

Deployment: docker-compose.yml changes require service restart;
nginx.conf changes require nginx container restart; Home Assistant
changes may require full restart if storage modified; always test
normalized URLs after configuration changes.

## Documentation sync (REQUIRED)

Any code, config, or infrastructure change MUST update every doc that
describes the changed behavior — `README.md`, `AGENTS.md`,
`NETWORK-ACCESS.md`, `BACKUPS_README.md`, `.devin/rules/` (if
recreated) — in the **same PR**. Docs must reflect current state: no
retired services, dead `.local` routes, or removed containers/tunnels
left described as active. If you notice stale docs while working on
something else, fix them or flag them to the user.
