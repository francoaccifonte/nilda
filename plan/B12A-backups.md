# B12A — Backups

## Scope
- Nightly `pg_dump` (scheduler) → mounted volume on homelab; `make backup` / `make restore`.

## Acceptance criteria
- A backup file appears in the homelab volume after the scheduled run; `make restore` restores it into a fresh DB.

## Handoff notes
