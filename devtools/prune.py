import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from devtools.cluster import Cluster
from devtools.worktree_db_name import MAIN_DB, worktree_db_name

AGENT_BRANCHES = "refs/heads/worktree-agent-*"


@dataclass(frozen=True)
class Worktree:
    path: Path
    branch: str | None


def prune(
    cluster: Cluster,
    main: Path,
    current: Path,
    report: Callable[[str], None] = print,
    main_db: str = MAIN_DB,
) -> None:
    """Remove merged worktrees with their branches and databases, then orphan DBs."""
    _git(main, "fetch", "--quiet", "--prune", "origin")
    main_worktree, *linked = _worktrees(main)
    kept_dbs = {main_db, f"{main_db}_backup"}
    kept_branches = {main_worktree.branch}
    for worktree in linked:
        db = worktree_db_name(worktree.path, main_db)
        reason = _reason_to_keep(main, worktree, current)
        if reason:
            report(f"Kept {worktree.path}: {reason}")
            kept_dbs.add(db)
            kept_branches.add(worktree.branch)
            continue
        _git(main, "worktree", "remove", str(worktree.path))
        branch = ""
        if worktree.branch:
            _git(main, "branch", "-D", worktree.branch)
            branch = f", branch {worktree.branch}"
        cluster.drop(db)
        report(f"Removed {worktree.path}{branch}, database {db}")

    agent_branches = _git(
        main, "for-each-ref", "--format=%(refname:short)", AGENT_BRANCHES
    )
    for branch in agent_branches.splitlines():
        if branch not in kept_branches and _merged(main, branch):
            _git(main, "branch", "-D", branch)
            report(f"Removed branch {branch}")

    for db in cluster.list_databases():
        if db.startswith(f"{main_db}_") and db not in kept_dbs:
            cluster.drop(db)
            report(f"Removed database {db}")


def _worktrees(main: Path) -> list[Worktree]:
    """Every worktree of the repository, the main checkout first."""
    worktrees = []
    for block in _git(main, "worktree", "list", "--porcelain").split("\n\n"):
        fields = dict(line.partition(" ")[::2] for line in block.splitlines())
        branch = fields.get("branch", "").removeprefix("refs/heads/") or None
        worktrees.append(Worktree(Path(fields["worktree"]), branch))
    return worktrees


def _reason_to_keep(main: Path, worktree: Worktree, current: Path) -> str | None:
    if worktree.path.resolve() == current.resolve():
        return "it is the current checkout"
    if not worktree.path.is_dir():
        return "its directory is missing; run git worktree prune"
    if _git(worktree.path, "status", "--porcelain"):
        return "it has uncommitted changes"
    if _git(worktree.path, "rev-list", "HEAD", "--not", "--remotes"):
        return "it has commits that are not on origin"
    if not (_merged(main, "HEAD", worktree.path) or _upstream_gone(main, worktree)):
        return "it is not merged into origin/master"
    return None


def _merged(main: Path, rev: str, checkout: Path | None = None) -> bool:
    ancestor = subprocess.run(
        ["git", "-C", str(checkout or main), "merge-base", "--is-ancestor", rev]
        + ["origin/master"],
        capture_output=True,
    )
    return ancestor.returncode == 0


def _upstream_gone(main: Path, worktree: Worktree) -> bool:
    if not worktree.branch:
        return False
    track = _git(
        main,
        "for-each-ref",
        "--format=%(upstream:track)",
        f"refs/heads/{worktree.branch}",
    )
    return track == "[gone]"


def _git(checkout: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(checkout), *args], check=True, capture_output=True, text=True
    ).stdout.strip()
