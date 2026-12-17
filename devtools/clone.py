"""Create the worktree's database as a copy of the main checkout's."""

import os
import subprocess
from urllib.parse import urlparse

MAIN_DB = "nilda"


def target() -> str:
    return urlparse(os.environ["DATABASE_URL"]).path.lstrip("/")


def copy(src: str, dst: str) -> None:
    dump = subprocess.Popen(["pg_dump", "--no-owner", src], stdout=subprocess.PIPE)
    subprocess.run(
        ["psql", "-q", "-v", "ON_ERROR_STOP=1", dst], stdin=dump.stdout, check=True
    )
    if dump.wait():
        raise subprocess.CalledProcessError(dump.returncode, "pg_dump")


def clone() -> None:
    db = target()
    subprocess.run(["createdb", db], check=True)
    sql = f"SELECT 1 FROM pg_database WHERE datname='{MAIN_DB}'"
    found = subprocess.run(
        ["psql", "-d", "postgres", "-tAc", sql],
        capture_output=True,
        text=True,
        check=True,
    )
    if found.stdout.strip():
        copy(MAIN_DB, db)
