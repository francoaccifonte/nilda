from pathlib import Path

import pytest

from devtools.clone import clone
from devtools.generation import cloned_from, set_generation
from devtools.refusal import Refusal
from devtools.tests.fake_cluster import FakeCluster, FakeDb, FakeMigrate

INITIAL = ("accounts", "0001_initial")
DISK = {INITIAL, ("sessions", "0001_initial")}
CHECKOUT = Path("/worktree")


@pytest.fixture
def cluster() -> FakeCluster:
    cluster = FakeCluster(dbs={"nilda": FakeDb(rows=["Home"], applied={INITIAL})})
    set_generation(cluster, "nilda", 3)
    return cluster


@pytest.fixture
def migrate(cluster: FakeCluster) -> FakeMigrate:
    return FakeMigrate(cluster, DISK)


def test_copies_main_and_records_its_generation(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    clone(cluster, "nilda_wt", DISK, CHECKOUT, migrate)

    assert cluster.dbs["nilda_wt"].rows == ["Home"]
    assert cloned_from(cluster, "nilda_wt") == 3


def test_migrates_the_copy_with_the_worktrees_code(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    clone(cluster, "nilda_wt", DISK, CHECKOUT, migrate)

    assert migrate.calls == [(CHECKOUT, cluster.url("nilda_wt"))]
    assert cluster.dbs["nilda_wt"].applied == DISK


def test_leaves_the_database_empty_without_main(migrate: FakeMigrate) -> None:
    cluster = FakeCluster()

    clone(cluster, "nilda_wt", DISK, CHECKOUT, migrate)

    assert cluster.dbs["nilda_wt"] == FakeDb()
    assert migrate.calls == []


def test_refuses_and_drops_when_main_has_unknown_migrations(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    cluster.dbs["nilda"].applied.add(("accounts", "0099_future"))

    with pytest.raises(Refusal, match="does not define: accounts.0099_future"):
        clone(cluster, "nilda_wt", DISK, CHECKOUT, migrate)

    assert not cluster.exists("nilda_wt")
    assert migrate.calls == []


def test_drops_the_database_when_migrating_fails(cluster: FakeCluster) -> None:
    def failing(checkout: Path, url: str) -> None:
        raise RuntimeError("migrate failed")

    with pytest.raises(RuntimeError, match="migrate failed"):
        clone(cluster, "nilda_wt", DISK, CHECKOUT, failing)

    assert not cluster.exists("nilda_wt")


def test_keeps_an_existing_database(cluster: FakeCluster, migrate: FakeMigrate) -> None:
    cluster.dbs["nilda_wt"] = FakeDb(rows=["Mine"])

    with pytest.raises(ValueError, match="already exists"):
        clone(cluster, "nilda_wt", DISK, CHECKOUT, migrate)

    assert cluster.dbs["nilda_wt"].rows == ["Mine"]
