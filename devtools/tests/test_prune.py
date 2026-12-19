from pathlib import Path

import pytest

from devtools.prune import db_name, prune
from devtools.tests.conftest import Shell

LIST_DBS = "psql -d postgres -tAc SELECT datname FROM pg_database"


def worktree(root: Path, name: str) -> str:
    path = root / name
    path.mkdir()
    (path / ".git").write_text(f"gitdir: /repo/.git/worktrees/{name}\n")
    return str(path)


@pytest.fixture
def worktrees(shell: Shell, tmp_path: Path) -> dict[str, str]:
    paths = {name: worktree(tmp_path, name) for name in ["Gone", "dirty", "live"]}
    blocks = ["worktree /repo\nbranch refs/heads/master"] + [
        f"worktree {path}\nbranch refs/heads/{name}" for name, path in paths.items()
    ]
    shell.outputs["git worktree list"] = "\n\n".join(blocks) + "\n"
    track = "git for-each-ref --format=%(upstream:track) refs/heads/"
    shell.outputs[track + "Gone"] = "[gone]\n"
    shell.outputs[track + "dirty"] = "[gone]\n"
    shell.outputs[f"git -C {paths['dirty']} status"] = " M file.py\n"
    return paths


def test_db_name_is_derived_from_the_worktree_git_dir(tmp_path: Path) -> None:
    assert db_name(worktree(tmp_path, "Feat-A")) == "nilda_feat_a"


def test_prune_removes_clean_worktrees_whose_branch_is_gone(
    shell: Shell, worktrees: dict[str, str]
) -> None:
    prune()

    assert f"git worktree remove {worktrees['Gone']}" in shell.commands
    assert "git branch -D Gone" in shell.commands
    assert "dropdb --if-exists --force nilda_gone" in shell.commands


def test_prune_keeps_dirty_and_live_worktrees(
    shell: Shell, worktrees: dict[str, str]
) -> None:
    prune()

    removed = [c for c in shell.commands if c.startswith("git worktree remove")]
    assert removed == [f"git worktree remove {worktrees['Gone']}"]


def test_prune_removes_merged_agent_branches_but_not_checked_out_ones(
    shell: Shell, worktrees: dict[str, str]
) -> None:
    shell.outputs["git branch --merged"] = (
        "  worktree-agent-1\n* worktree-agent-2\n+ worktree-agent-3\n"
    )

    prune()

    deleted = [c for c in shell.commands if c.startswith("git branch -D worktree")]
    assert deleted == ["git branch -D worktree-agent-1"]


def test_prune_drops_only_orphan_databases(
    shell: Shell, worktrees: dict[str, str]
) -> None:
    shell.outputs[LIST_DBS] = "nilda_backup\nnilda_live\nnilda_dirty\nnilda_old\n"

    prune()

    dropped = [c for c in shell.commands if c.startswith("dropdb --force")]
    assert dropped == ["dropdb --force nilda_old"]
