"""Remove merged branches, their worktrees and databases, and orphan databases."""

import re
import subprocess
from pathlib import Path

from devtools.clone import MAIN_DB
from devtools.promote import BACKUP_DB

BRANCHES = "--format=%(refname:short)\t%(upstream)\t%(worktreepath)"
AGENT_PREFIX = "worktree-agent-"


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, check=True
    ).stdout


def db_name(path: str) -> str:
    gitdir = Path(path, ".git").read_text().removeprefix("gitdir:").strip()
    return "nilda_" + re.sub("[^a-z0-9]", "_", Path(gitdir).name.lower())


def linked_worktrees() -> list[str]:
    blocks = git("worktree", "list", "--porcelain").strip().split("\n\n")[1:]
    return [block.splitlines()[0].removeprefix("worktree ") for block in blocks]


def skip_reason(branch: str, upstream: str, path: str, merged: set[str]) -> str:
    """Why a branch stays; empty when it is merged and nothing local is lost."""
    if branch not in merged:
        return "not merged into origin/master"
    if not upstream and not branch.startswith(AGENT_PREFIX):
        return "never pushed"
    if path and git("-C", path, "status", "--porcelain"):
        return "uncommitted changes"
    return ""


def prune_branches(verbose: bool) -> None:
    linked = set(linked_worktrees())
    merged = set(
        git("branch", "--merged", "origin/master", "--format=%(refname:short)").split()
    )
    for line in git("for-each-ref", BRANCHES, "refs/heads/").splitlines():
        branch, upstream, path = line.split("\t")
        if branch == "master" or (path and path not in linked):
            continue
        reason = skip_reason(branch, upstream, path, merged)
        if reason:
            if verbose:
                print(f"Skipped {path or branch}: {reason}")
            continue
        if path:
            db = db_name(path)
            git("worktree", "remove", path)
            subprocess.run(["dropdb", "--if-exists", "--force", db], check=True)
            print(f"Removed worktree {path} and database {db}")
        git("branch", "-D", branch)
        print(f"Removed branch {branch}")


def prune(verbose: bool = False) -> None:
    git("fetch", "--prune")
    prune_branches(verbose)
    keep = {MAIN_DB, BACKUP_DB} | {db_name(path) for path in linked_worktrees()}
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
