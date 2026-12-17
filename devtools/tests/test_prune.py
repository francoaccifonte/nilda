import uuid
from collections.abc import Iterator
from pathlib import Path

import pytest

from devtools.cluster import Cluster
from devtools.prune import prune
from devtools.tests.git_repos import commit, git, repo_with_origin
from devtools.worktree_db_name import worktree_db_name


@pytest.fixture
def main_db(cluster: Cluster) -> Iterator[str]:
    """A unique stand-in for nilda, so prune only sees this test's databases."""
    name = f"nilda_t_{uuid.uuid4().hex[:12]}"
    yield name
    for db in cluster.list_databases():
        if db == name or db.startswith(f"{name}_"):
            cluster.drop(db)


@pytest.fixture
def main(tmp_path: Path) -> Path:
    return repo_with_origin(tmp_path)


def _worktree(
    main: Path, cluster: Cluster, main_db: str, name: str, branch: str | None = None
) -> Path:
    """A linked worktree off master, with its database."""
    path = main.parent / name
    if branch:
        git(main, "worktree", "add", "-q", "-b", branch, str(path), "master")
    else:
        git(main, "worktree", "add", "-q", "--detach", str(path), "master")
    cluster.create(worktree_db_name(path, main_db))
    return path


def _push_feature(path: Path, branch: str) -> None:
    commit(path, f"{branch}-work")
    git(path, "push", "-q", "-u", "origin", branch)


def _merge_and_delete(main: Path, branch: str) -> None:
    """Like merging a pull request on GitHub: merge into master, delete the branch."""
    git(main, "fetch", "-q", "origin")
    git(main, "merge", "-q", "--no-ff", "-m", f"Merge {branch}", f"origin/{branch}")
    git(main, "push", "-q", "origin", "master", f":{branch}")


def _run(cluster: Cluster, main: Path, main_db: str, current: Path) -> list[str]:
    lines: list[str] = []
    prune(cluster, main, current, report=lines.append, main_db=main_db)
    return lines


def test_removes_a_merged_worktree_with_its_branch_and_database(
    cluster: Cluster, main: Path, main_db: str
) -> None:
    path = _worktree(main, cluster, main_db, "wt-merged", "feat")
    _push_feature(path, "feat")
    _merge_and_delete(main, "feat")
    db = worktree_db_name(path, main_db)

    lines = _run(cluster, main, main_db, main)

    assert lines == [f"Removed {path}, branch feat, database {db}"]
    assert not path.exists()
    assert git(main, "branch", "--list", "feat") == ""
    assert not cluster.exists(db)


def test_removes_a_worktree_whose_branch_was_merged_elsewhere(
    cluster: Cluster, main: Path, main_db: str
) -> None:
    git(main, "push", "-q", "origin", "master:base")
    path = _worktree(main, cluster, main_db, "wt-stacked", "feat")
    _push_feature(path, "feat")
    git(main, "push", "-q", "origin", "origin/feat:refs/heads/base", ":feat")

    lines = _run(cluster, main, main_db, main)

    assert lines[0].startswith(f"Removed {path}")
    assert not path.exists()


def test_removes_a_clean_detached_worktree_at_master(
    cluster: Cluster, main: Path, main_db: str
) -> None:
    path = _worktree(main, cluster, main_db, "wt-detached")
    db = worktree_db_name(path, main_db)

    lines = _run(cluster, main, main_db, main)

    assert lines == [f"Removed {path}, database {db}"]
    assert not cluster.exists(db)


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ("dirty", "it has uncommitted changes"),
        ("unpushed", "it has commits that are not on origin"),
        ("unmerged", "it is not merged into origin/master"),
    ],
)
def test_keeps_worktrees_with_work_in_them(
    cluster: Cluster, main: Path, main_db: str, change: str, reason: str
) -> None:
    path = _worktree(main, cluster, main_db, "wt-busy", "feat")
    if change == "dirty":
        (path / "scratch").write_text("x")
    elif change == "unpushed":
        commit(path, "local")
    else:
        _push_feature(path, "feat")

    lines = _run(cluster, main, main_db, main)

    assert lines == [f"Kept {path}: {reason}"]
    assert path.exists()
    assert cluster.exists(worktree_db_name(path, main_db))


def test_keeps_the_current_worktree(cluster: Cluster, main: Path, main_db: str) -> None:
    path = _worktree(main, cluster, main_db, "wt-here")

    lines = _run(cluster, main, main_db, path)

    assert lines == [f"Kept {path}: it is the current checkout"]


def test_removes_merged_agent_branches_only(
    cluster: Cluster, main: Path, main_db: str
) -> None:
    git(main, "branch", "worktree-agent-done", "master")
    git(main, "switch", "-q", "-c", "worktree-agent-open")
    commit(main, "open")
    git(main, "switch", "-q", "master")

    lines = _run(cluster, main, main_db, main)

    assert lines == ["Removed branch worktree-agent-done"]
    assert git(main, "branch", "--list", "worktree-agent-*") == "worktree-agent-open"


def test_keeps_the_agent_branch_checked_out_in_main(
    cluster: Cluster, main: Path, main_db: str
) -> None:
    git(main, "switch", "-q", "-c", "worktree-agent-here")

    assert _run(cluster, main, main_db, main) == []


def test_drops_orphaned_databases_and_keeps_main_and_backup(
    cluster: Cluster, main: Path, main_db: str
) -> None:
    for db in (main_db, f"{main_db}_backup", f"{main_db}_gone"):
        cluster.create(db)

    lines = _run(cluster, main, main_db, main)

    assert lines == [f"Removed database {main_db}_gone"]
    assert cluster.exists(main_db)
    assert cluster.exists(f"{main_db}_backup")
