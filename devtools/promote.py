"""Replace the main checkout's database with the worktree's, keeping a backup."""

import subprocess

from devtools.clone import MAIN_DB, copy, target

BACKUP_DB = "nilda_backup"
STAGED_DB = "nilda_promoting"


def promote() -> None:
    db = target()
    if db == MAIN_DB:
        raise RuntimeError("db-promote only runs in a linked worktree")
    for old in [STAGED_DB, BACKUP_DB]:
        subprocess.run(["dropdb", "--if-exists", "--force", old], check=True)
    copy(db, STAGED_DB)
    copy(MAIN_DB, BACKUP_DB)
    subprocess.run(["dropdb", "--force", MAIN_DB], check=True)
    rename = f'ALTER DATABASE "{STAGED_DB}" RENAME TO "{MAIN_DB}"'
    subprocess.run(["psql", "-d", "postgres", "-c", rename], check=True)
