from dataclasses import dataclass
from pathlib import Path

import pytest

from devtools.prune import AGENT_BRANCHES, prune
from devtools.tests.fake_cluster import FakeCluster, FakeDb
from devtools.tests.fake_git import FakeGit

MAIN = Path("/main")
SHORT_REF = "--format=%(refname:short)"


@dataclass
class Linked:
    name: str
    branch: str | None = None
    dirty: bool = False
    unpushed: bool = False
    merged: bool = True
    upstream_gone: bool = False


def _setup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *linked: Linked,
    main_branch: str = "master",
    agent_branches: str = "",
) -> tuple[FakeGit, FakeCluster, dict[str, Path]]:
    """Fake git describing the linked worktrees, and a cluster with their databases."""
    fake = FakeGit()
    cluster = FakeCluster(dbs={"nilda": FakeDb()})
    paths = {}
    blocks = [f"worktree {MAIN}\nHEAD a\nbranch refs/heads/{main_branch}"]
    for wt in linked:
        path = tmp_path / wt.name
        path.mkdir()
        (path / ".git").write_text(f"gitdir: /main/.git/worktrees/{wt.name}\n")
        paths[wt.name] = path
        cluster.dbs[f"nilda_{wt.name}"] = FakeDb()
        ref = f"branch refs/heads/{wt.branch}" if wt.branch else "detached"
        blocks.append(f"worktree {path}\nHEAD b\n{ref}")
        p = str(path)
        fake.answers[(p, "status", "--porcelain")] = "?? x" if wt.dirty else ""
        fake.answers[(p, "rev-list", "HEAD", "--not", "--remotes")] = (
            "c" if wt.unpushed else ""
        )
        if wt.merged:
            fake.succeeds.add(
                (p, "merge-base", "--is-ancestor", "HEAD", "origin/master")
            )
        if wt.branch and wt.upstream_gone:
            fake.answers[
                (
                    str(MAIN),
                    "for-each-ref",
                    "--format=%(upstream:track)",
                    f"refs/heads/{wt.branch}",
                )
            ] = "[gone]"
    fake.answers[(str(MAIN), "worktree", "list", "--porcelain")] = "\n\n".join(blocks)
    fake.answers[(str(MAIN), "for-each-ref", SHORT_REF, AGENT_BRANCHES)] = (
        agent_branches
    )
    fake.install(monkeypatch, "devtools.prune")
    return fake, cluster, paths


def _run(cluster: FakeCluster, current: Path = MAIN) -> list[str]:
    lines: list[str] = []
    prune(cluster, MAIN, current, report=lines.append)
    return lines


def test_removes_a_merged_worktree_with_its_branch_and_database(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake, cluster, paths = _setup(tmp_path, monkeypatch, Linked("wt", "feat"))

    lines = _run(cluster)

    assert lines == [f"Removed {paths['wt']}, branch feat, database nilda_wt"]
    assert (str(MAIN), "worktree", "remove", str(paths["wt"])) in fake.calls
    assert (str(MAIN), "branch", "-D", "feat") in fake.calls
    assert not cluster.exists("nilda_wt")


def test_fetches_and_prunes_origin_first(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake, cluster, _ = _setup(tmp_path, monkeypatch)

    _run(cluster)

    assert fake.calls[0] == (str(MAIN), "fetch", "--quiet", "--prune", "origin")


def test_removes_a_worktree_whose_upstream_is_gone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    wt = Linked("wt", "feat", merged=False, upstream_gone=True)
    _, cluster, _ = _setup(tmp_path, monkeypatch, wt)

    assert _run(cluster)[0].startswith("Removed")


def test_removes_a_detached_worktree_without_deleting_a_branch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake, cluster, paths = _setup(tmp_path, monkeypatch, Linked("wt"))

    assert _run(cluster) == [f"Removed {paths['wt']}, database nilda_wt"]
    assert not any(call[1:3] == ("branch", "-D") for call in fake.calls)


@pytest.mark.parametrize(
    ("worktree", "reason"),
    [
        (Linked("wt", "feat", dirty=True), "it has uncommitted changes"),
        (Linked("wt", "feat", unpushed=True), "it has commits that are not on origin"),
        (Linked("wt", "feat", merged=False), "it is not merged into origin/master"),
    ],
)
def test_keeps_worktrees_with_work_in_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, worktree: Linked, reason: str
) -> None:
    fake, cluster, paths = _setup(tmp_path, monkeypatch, worktree)

    assert _run(cluster) == [f"Kept {paths['wt']}: {reason}"]
    assert cluster.exists("nilda_wt")
    assert not any(call[1:3] == ("worktree", "remove") for call in fake.calls)


def test_keeps_the_current_worktree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, cluster, paths = _setup(tmp_path, monkeypatch, Linked("wt", "feat"))

    assert _run(cluster, current=paths["wt"]) == [
        f"Kept {paths['wt']}: it is the current checkout"
    ]


def test_removes_merged_agent_branches_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake, cluster, _ = _setup(
        tmp_path, monkeypatch, agent_branches="worktree-agent-done\nworktree-agent-open"
    )
    fake.succeeds.add(
        (
            str(MAIN),
            "merge-base",
            "--is-ancestor",
            "worktree-agent-done",
            "origin/master",
        )
    )

    assert _run(cluster) == ["Removed branch worktree-agent-done"]
    assert (str(MAIN), "branch", "-D", "worktree-agent-open") not in fake.calls


def test_keeps_agent_branches_checked_out_in_a_worktree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake, cluster, _ = _setup(
        tmp_path,
        monkeypatch,
        Linked("wt", "worktree-agent-busy", dirty=True),
        main_branch="worktree-agent-here",
        agent_branches="worktree-agent-here\nworktree-agent-busy",
    )
    fake.succeeds |= {
        (str(MAIN), "merge-base", "--is-ancestor", branch, "origin/master")
        for branch in ("worktree-agent-here", "worktree-agent-busy")
    }

    assert not any(line.startswith("Removed branch") for line in _run(cluster))


def test_drops_orphaned_databases_and_keeps_main_and_backup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, cluster, _ = _setup(tmp_path, monkeypatch)
    cluster.dbs.update(nilda_backup=FakeDb(), nilda_gone=FakeDb(), other=FakeDb())

    assert _run(cluster) == ["Removed database nilda_gone"]
    assert cluster.list_databases() == ["nilda", "nilda_backup", "other"]
