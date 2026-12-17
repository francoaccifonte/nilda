import subprocess
from pathlib import Path

import pytest

from devtools.main_checkout import main_checkout, readiness_problems
from devtools.tests.git_repos import commit, git, repo_with_origin


@pytest.fixture
def main(tmp_path: Path) -> Path:
    return repo_with_origin(tmp_path)


def test_main_checkout_of_a_linked_worktree(main: Path, tmp_path: Path) -> None:
    linked = tmp_path / "linked"
    git(main, "worktree", "add", "-q", "--detach", str(linked))

    assert main_checkout(linked) == main
    assert main_checkout(main) == main


def test_a_clean_up_to_date_master_is_ready(main: Path) -> None:
    assert readiness_problems(main) == []


def test_another_branch(main: Path) -> None:
    git(main, "switch", "-q", "-c", "feature")

    assert readiness_problems(main) == ["it is on feature, not master"]


def test_detached_head(main: Path) -> None:
    git(main, "switch", "-q", "--detach")

    assert readiness_problems(main) == ["it is on a detached HEAD, not master"]


def test_uncommitted_changes(main: Path) -> None:
    (main / "untracked").write_text("x")

    assert readiness_problems(main) == ["it has uncommitted changes"]


def test_behind_origin(main: Path, tmp_path: Path) -> None:
    other = tmp_path / "other"
    subprocess.run(["git", "clone", "-q", str(tmp_path / "origin.git"), str(other)])
    commit(other, "second")
    git(other, "push", "-q", "origin", "master")

    assert readiness_problems(main) == ["it is not at origin/master"]


def test_ahead_of_origin(main: Path) -> None:
    commit(main, "local")

    assert readiness_problems(main) == ["it is not at origin/master"]


def test_lists_every_problem(main: Path) -> None:
    git(main, "switch", "-q", "-c", "feature")
    commit(main, "local")
    (main / "untracked").write_text("x")

    assert readiness_problems(main) == [
        "it is on feature, not master",
        "it has uncommitted changes",
        "it is not at origin/master",
    ]
