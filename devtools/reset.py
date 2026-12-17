"""Replace the worktree's database with a fresh copy of the main checkout's."""

import subprocess

from devtools.clone import MAIN_DB, clone, target


def reset() -> None:
    db = target()
    if db == MAIN_DB:
        raise RuntimeError("db-reset only runs in a linked worktree")
    subprocess.run(["dropdb", "--if-exists", "--force", db], check=True)
    clone()
