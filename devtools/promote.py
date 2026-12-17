"""Replace the main checkout's database with the worktree's, keeping a backup."""

import subprocess

from devtools.clone import MAIN_DB, copy, target

BACKUP_DB = "nilda_backup"


def promote() -> None:
    db = target()
    if db == MAIN_DB:
        raise RuntimeError("db-promote only runs in a linked worktree")
    subprocess.run(["dropdb", "--if-exists", "--force", BACKUP_DB], check=True)
    subprocess.run(["createdb", BACKUP_DB], check=True)
    copy(MAIN_DB, BACKUP_DB)
    subprocess.run(["dropdb", "--force", MAIN_DB], check=True)
    subprocess.run(["createdb", MAIN_DB], check=True)
    copy(db, MAIN_DB)
