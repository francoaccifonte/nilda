# B12A — Backups

## Scope
- Nightly `pg_dump` (scheduler) → S3 on AWS, → mounted volume on homelab; `make backup` / `make restore`.
- S3 backup bucket (private, encrypted, lifecycle 30d); instance role: S3 backup prefix.

## Acceptance criteria
- A backup file appears in S3 after the scheduled run; `make restore` restores it into a fresh DB.
- A backup file appears in the homelab volume after the scheduled run.

## Handoff notes
