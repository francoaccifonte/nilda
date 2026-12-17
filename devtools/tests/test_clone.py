import subprocess
from collections.abc import Callable

import psycopg
import pytest

from devtools.clone import clone
from devtools.cluster import Cluster
from devtools.generation import cloned_from, set_generation
from devtools.migrate import migrate
from devtools.migrations_on_disk import disk_migrations
from devtools.refusal import Refusal
from devtools.schema_file import REPO


@pytest.fixture
def main(cluster: Cluster, make_db: Callable[[], str]) -> str:
    """A migrated stand-in for main's database, with one household and generation 3."""
    db = make_db()
    migrate(REPO, cluster.url(db))
    with psycopg.connect(cluster.url(db), autocommit=True) as conn:
        conn.execute("INSERT INTO accounts_household (name) VALUES ('Home')")
    set_generation(cluster, db, 3)
    return db


def _households(cluster: Cluster, db: str) -> list[tuple[str, ...]]:
    with psycopg.connect(cluster.url(db)) as conn:
        return conn.execute("SELECT name FROM accounts_household").fetchall()


def test_copies_main_and_records_its_generation(
    cluster: Cluster, main: str, db_name: str
) -> None:
    clone(cluster, db_name, disk_migrations(), REPO, main=main)

    assert _households(cluster, db_name) == [("Home",)]
    assert cloned_from(cluster, db_name) == 3


def test_migrates_the_copy(cluster: Cluster, main: str, db_name: str) -> None:
    with psycopg.connect(cluster.url(main), autocommit=True) as conn:
        conn.execute("DELETE FROM django_migrations WHERE app = 'sessions'")
        conn.execute("DROP TABLE django_session")

    clone(cluster, db_name, disk_migrations(), REPO, main=main)

    assert ("sessions", "0001_initial") in cluster.applied_migrations(db_name)


def test_leaves_the_database_empty_without_main(cluster: Cluster, db_name: str) -> None:
    missing = f"{db_name}_main"

    clone(cluster, db_name, disk_migrations(), REPO, main=missing)

    assert cluster.exists(db_name)
    assert cluster.applied_migrations(db_name) == set()


def test_refuses_and_drops_when_main_has_unknown_migrations(
    cluster: Cluster, main: str, db_name: str
) -> None:
    with psycopg.connect(cluster.url(main), autocommit=True) as conn:
        conn.execute(
            "INSERT INTO django_migrations (app, name, applied)"
            " VALUES ('accounts', '0099_future', now())"
        )

    with pytest.raises(Refusal, match="does not define: accounts.0099_future"):
        clone(cluster, db_name, disk_migrations(), REPO, main=main)

    assert not cluster.exists(db_name)


def test_drops_the_database_when_migrating_fails(
    cluster: Cluster, main: str, db_name: str
) -> None:
    with pytest.raises(subprocess.CalledProcessError):
        clone(cluster, db_name, disk_migrations(), REPO / "missing", main=main)

    assert not cluster.exists(db_name)


def test_refuses_mains_own_database(cluster: Cluster, main: str) -> None:
    with pytest.raises(Refusal, match="clone runs in linked worktrees"):
        clone(cluster, main, disk_migrations(), REPO, main=main)

    assert _households(cluster, main) == [("Home",)]


def test_keeps_an_existing_database(
    cluster: Cluster, main: str, make_db: Callable[[], str]
) -> None:
    existing = make_db()

    with pytest.raises(psycopg.errors.DuplicateDatabase):
        clone(cluster, existing, disk_migrations(), REPO, main=main)

    assert cluster.exists(existing)
