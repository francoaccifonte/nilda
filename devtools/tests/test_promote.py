from pathlib import Path

import pytest

from devtools.generation import cloned_from, generation, set_cloned_from, set_generation
from devtools.promote import promote
from devtools.refusal import Refusal
from devtools.tests.fake_cluster import FakeCluster, FakeDb, FakeMigrate

INITIAL = ("accounts", "0001_initial")
SESSIONS = ("sessions", "0001_initial")
MAIN_CHECKOUT = Path("/main")


def _ready(_: Path) -> list[str]:
    return []


@pytest.fixture
def cluster() -> FakeCluster:
    cluster = FakeCluster(
        dbs={
            "nilda": FakeDb(rows=["Main"], applied={INITIAL, SESSIONS}, schema="s"),
            "nilda_wt": FakeDb(
                rows=["Worktree"], applied={INITIAL, SESSIONS}, schema="s"
            ),
        }
    )
    set_generation(cluster, "nilda", 2)
    set_cloned_from(cluster, "nilda_wt", 2)
    return cluster


@pytest.fixture
def migrate(cluster: FakeCluster) -> FakeMigrate:
    return FakeMigrate(cluster, {INITIAL, SESSIONS}, schema="s")


def _promote(cluster: FakeCluster, migrate: FakeMigrate, force: bool = False) -> None:
    promote(cluster, "nilda_wt", MAIN_CHECKOUT, force, _ready, migrate)


def test_replaces_main_and_keeps_a_backup(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    _promote(cluster, migrate)

    assert cluster.dbs["nilda"].rows == ["Worktree"]
    assert cluster.dbs["nilda_backup"].rows == ["Main"]
    assert generation(cluster, "nilda") == 3
    assert cloned_from(cluster, "nilda_wt") == 3


def test_replaces_the_previous_backup(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    cluster.dbs["nilda_backup"] = FakeDb(rows=["Old"])

    _promote(cluster, migrate)

    assert cluster.dbs["nilda_backup"].rows == ["Main"]


def test_migrates_main_with_the_main_checkouts_code_before_comparing(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    cluster.dbs["nilda"].applied = {INITIAL}

    _promote(cluster, migrate)

    assert migrate.calls == [(MAIN_CHECKOUT, cluster.url("nilda"))]
    assert cluster.dbs["nilda"].rows == ["Worktree"]


def test_refuses_mains_own_database(cluster: FakeCluster, migrate: FakeMigrate) -> None:
    with pytest.raises(Refusal, match="db-promote runs in linked worktrees"):
        promote(cluster, "nilda", MAIN_CHECKOUT, False, _ready, migrate)


def test_refuses_without_a_main_database(migrate: FakeMigrate) -> None:
    cluster = FakeCluster(dbs={"nilda_wt": FakeDb()})

    with pytest.raises(
        Refusal, match="does not exist; run make db in the main checkout"
    ):
        promote(cluster, "nilda_wt", MAIN_CHECKOUT, False, _ready, migrate)


def test_refuses_when_the_main_checkout_is_not_ready(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    def not_ready(_: Path) -> list[str]:
        return ["it is on feature, not master", "it has uncommitted changes"]

    with pytest.raises(
        Refusal,
        match="not ready: it is on feature, not master; it has uncommitted changes",
    ):
        promote(cluster, "nilda_wt", MAIN_CHECKOUT, False, not_ready, migrate)

    assert cluster.dbs["nilda"].rows == ["Main"]


def test_refuses_when_main_was_promoted_since_the_clone(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    set_cloned_from(cluster, "nilda_wt", 1)

    with pytest.raises(Refusal, match=r"generation 1, now 2\). Run make db-reset"):
        _promote(cluster, migrate)

    assert cluster.dbs["nilda"].rows == ["Main"]
    assert migrate.calls == []


def test_force_overrides_the_generation_check(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    set_cloned_from(cluster, "nilda_wt", 1)

    _promote(cluster, migrate, force=True)

    assert cluster.dbs["nilda"].rows == ["Worktree"]
    assert cloned_from(cluster, "nilda_wt") == 3


def test_refuses_when_the_schemas_differ(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    cluster.dbs["nilda_wt"].schema = "s\nextra"

    with pytest.raises(Refusal, match=r"(?s)does not match .*\+extra"):
        _promote(cluster, migrate)

    assert cluster.dbs["nilda"].rows == ["Main"]


def test_refuses_when_applied_migrations_differ(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    cluster.dbs["nilda_wt"].applied.add(("accounts", "0099_draft"))

    with pytest.raises(Refusal, match="only in nilda_wt: accounts.0099_draft"):
        _promote(cluster, migrate)


def test_restores_main_when_copying_fails(
    cluster: FakeCluster, migrate: FakeMigrate, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken_copy(self: FakeCluster, src: str, dst: str) -> None:
        raise RuntimeError("copy failed")

    monkeypatch.setattr(FakeCluster, "copy", broken_copy)

    with pytest.raises(RuntimeError, match="copy failed"):
        _promote(cluster, migrate)

    assert cluster.dbs["nilda"].rows == ["Main"]
    assert generation(cluster, "nilda") == 2
    assert not cluster.exists("nilda_backup")
