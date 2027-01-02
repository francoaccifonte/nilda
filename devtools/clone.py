"""Create the worktree's database as a copy of the main checkout's."""

import os
import subprocess
from urllib.parse import urlparse

MAIN_DB = "nilda"


def target() -> str:
    return urlparse(os.environ["DATABASE_URL"]).path.lstrip("/")


def copy(src: str, dst: str) -> None:
    """Copy src's files byte for byte: a dump and restore rewrites constraints."""
    done = subprocess.run(["createdb", "-T", src, dst], capture_output=True, text=True)
    if "is being accessed by other users" in done.stderr:
        raise RuntimeError(
            f"Cannot copy {src}: it has open connections"
            " (a request in flight, a shell or psql). Retry."
        )
    if done.returncode:
        raise subprocess.CalledProcessError(
            done.returncode, done.args, done.stdout, done.stderr
        )


def clone() -> None:
    db = target()
    sql = f"SELECT 1 FROM pg_database WHERE datname='{MAIN_DB}'"
    found = subprocess.run(
        ["psql", "-d", "postgres", "-tAc", sql],
        capture_output=True,
        text=True,
        check=True,
    )
    if found.stdout.strip():
        copy(MAIN_DB, db)
    else:
        subprocess.run(["createdb", db], check=True)
