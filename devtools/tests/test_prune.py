from pathlib import Path

import pytest

from devtools.prune import db_name, prune
from devtools.tests.conftest import Shell

LIST_DBS = "psql -d postgres -tAc SELECT datname FROM pg_database"
BRANCHES = "git for-each-ref"


def worktree(root: Path, name: str) -> str:
    path = root / name
    path.mkdir()
    (path / ".git").write_text(f"gitdir: /repo/.git/worktrees/{name}\n")
    return str(path)


@pytest.fixture
def repo(shell: Shell, tmp_path: Path) -> dict[str, str]:
    """Worktrees Done (merged, clean), Dirty (merged) and Live (unmerged), plus
    plain branches old (merged), wip (unmerged), local (merged, never pushed)
    and worktree-agent-1 (merged, never pushed)."""
    paths = {name: worktree(tmp_path, name) for name in ["Done", "Dirty", "Live"]}
    blocks = ["worktree /repo\nHEAD abc\nbranch refs/heads/main-wip"] + [
        f"worktree {path}\nHEAD abc\nbranch refs/heads/{name}"
        for name, path in paths.items()
    ]
    shell.outputs["git worktree list"] = "\n\n".join(blocks) + "\n"
    rows = [f"{n}\trefs/remotes/origin/{n}\t{p}" for n, p in paths.items()] + [
        "master\trefs/remotes/origin/master\t",
        "main-wip\trefs/remotes/origin/main-wip\t/repo",
        "old\trefs/remotes/origin/old\t",
        "wip\trefs/remotes/origin/wip\t",
        "local\t\t",
        "worktree-agent-1\t\t",
    ]
    shell.outputs[BRANCHES] = "\n".join(rows) + "\n"
    shell.outputs["git branch --merged"] = (
        "master\nmain-wip\nDone\nDirty\nold\nlocal\nworktree-agent-1\n"
    )
    shell.outputs[f"git -C {paths['Dirty']} status"] = " M db/schema.sql\n"
    return paths


def test_db_name_is_derived_from_the_worktree_git_dir(tmp_path: Path) -> None:
    assert db_name(worktree(tmp_path, "Feat-A")) == "nilda_feat_a"


def test_prune_removes_merged_clean_worktrees_with_branch_and_database(
    shell: Shell, repo: dict[str, str]
) -> None:
    prune()

    removed = [c for c in shell.commands if c.startswith("git worktree remove")]
    assert removed == [f"git worktree remove {repo['Done']}"]
    assert "dropdb --if-exists --force nilda_done" in shell.commands


def test_prune_deletes_only_merged_pushed_or_agent_branches(
    shell: Shell, repo: dict[str, str]
) -> None:
    prune()

    deleted = [c for c in shell.commands if c.startswith("git branch -D")]
    assert deleted == [
        "git branch -D Done",
        "git branch -D old",
        "git branch -D worktree-agent-1",
    ]


def test_prune_is_silent_about_skips_by_default(
    shell: Shell, repo: dict[str, str], capsys: pytest.CaptureFixture[str]
) -> None:
    prune()

    assert "Skipped" not in capsys.readouterr().out


def test_prune_verbose_says_why_each_branch_stays(
    shell: Shell, repo: dict[str, str], capsys: pytest.CaptureFixture[str]
) -> None:
    prune(verbose=True)

    skipped = [ln for ln in capsys.readouterr().out.splitlines() if "Skipped" in ln]
    assert skipped == [
        f"Skipped {repo['Dirty']}: uncommitted changes",
        f"Skipped {repo['Live']}: not merged into origin/master",
        "Skipped wip: not merged into origin/master",
        "Skipped local: never pushed",
    ]


def test_prune_drops_only_orphan_databases(shell: Shell, repo: dict[str, str]) -> None:
    shell.outputs[LIST_DBS] = "nilda_backup\nnilda_live\nnilda_dirty\nnilda_old\n"

    prune()

    dropped = [c for c in shell.commands if c.startswith("dropdb --force")]
    assert dropped == ["dropdb --force nilda_old"]
