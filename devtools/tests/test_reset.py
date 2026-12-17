from pathlib import Path

import pytest

from devtools.refusal import Refusal
from devtools.reset import reset
from devtools.tests.fake_cluster import FakeCluster, FakeDb, FakeMigrate

INITIAL = ("accounts", "0001_initial")
DISK = {INITIAL}
CHECKOUT = Path("/worktree")


@pytest.fixture
def cluster() -> FakeCluster:
    return FakeCluster(dbs={"nilda": FakeDb(rows=["Main"], applied={INITIAL})})


@pytest.fixture
def migrate(cluster: FakeCluster) -> FakeMigrate:
    return FakeMigrate(cluster, DISK)


def test_replaces_the_worktree_database_with_mains(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    cluster.dbs["nilda_wt"] = FakeDb(rows=["Worktree"], applied={INITIAL})

    reset(cluster, "nilda_wt", DISK, CHECKOUT, migrate)

    assert cluster.dbs["nilda_wt"].rows == ["Main"]


def test_creates_a_missing_worktree_database(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    reset(cluster, "nilda_wt", DISK, CHECKOUT, migrate)

    assert cluster.dbs["nilda_wt"].rows == ["Main"]


def test_refuses_mains_own_database(cluster: FakeCluster, migrate: FakeMigrate) -> None:
    with pytest.raises(Refusal, match="db-reset runs in linked worktrees"):
        reset(cluster, "nilda", DISK, CHECKOUT, migrate)

    assert cluster.dbs["nilda"].rows == ["Main"]


def test_leaves_no_database_when_main_has_unknown_migrations(
    cluster: FakeCluster, migrate: FakeMigrate
) -> None:
    cluster.dbs["nilda_wt"] = FakeDb()
    cluster.dbs["nilda"].applied.add(("accounts", "0099_future"))

    with pytest.raises(Refusal, match="accounts.0099_future"):
        reset(cluster, "nilda_wt", DISK, CHECKOUT, migrate)

    assert not cluster.exists("nilda_wt")
