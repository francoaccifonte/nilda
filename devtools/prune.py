"""Remove merged worktrees, their branches and databases, and orphan databases."""

import re
import subprocess
from pathlib import Path

from devtools.clone import MAIN_DB
from devtools.promote import BACKUP_DB


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, check=True
    ).stdout


def db_name(path: str) -> str:
    gitdir = Path(path, ".git").read_text().removeprefix("gitdir:").strip()
    return "nilda_" + re.sub("[^a-z0-9]", "_", Path(gitdir).name.lower())


def linked_worktrees() -> list[tuple[str, str]]:
    blocks = git("worktree", "list", "--porcelain").strip().split("\n\n")[1:]
    worktrees = []
    for block in blocks:
        fields = dict(line.partition(" ")[::2] for line in block.splitlines())
        worktrees.append((fields["worktree"], fields.get("branch", "")))
    return worktrees


def prune() -> None:
    git("fetch", "--prune")
    for path, ref in linked_worktrees():
        if not ref:
            continue
        track = git("for-each-ref", "--format=%(upstream:track)", ref).strip()
        if track == "[gone]" and not git("-C", path, "status", "--porcelain"):
            db = db_name(path)
            git("worktree", "remove", path)
            git("branch", "-D", ref.removeprefix("refs/heads/"))
            subprocess.run(["dropdb", "--if-exists", "--force", db], check=True)
            print(f"Removed worktree {path}, branch {ref} and database {db}")
    merged = git("branch", "--merged", "origin/master", "--list", "worktree-agent-*")
    for line in merged.splitlines():
        if not line.startswith(("*", "+")):
            git("branch", "-D", line.strip())
            print(f"Removed branch {line.strip()}")
    keep = {MAIN_DB, BACKUP_DB} | {db_name(path) for path, _ in linked_worktrees()}
    sql = "SELECT datname FROM pg_database WHERE datname LIKE 'nilda\\_%'"
    dbs = subprocess.run(
        ["psql", "-d", "postgres", "-tAc", sql],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    for db in set(dbs) - keep:
        subprocess.run(["dropdb", "--force", db], check=True)
        print(f"Removed database {db}")
