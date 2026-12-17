from collections.abc import Callable

import psycopg
import pytest

from devtools.cluster import Cluster
from devtools.migrate import migrate
from devtools.migrations_on_disk import disk_migrations
from devtools.refusal import Refusal
from devtools.reset import reset
from devtools.schema_file import REPO


def _households(cluster: Cluster, db: str) -> list[tuple[str, ...]]:
    with psycopg.connect(cluster.url(db)) as conn:
        return conn.execute("SELECT name FROM accounts_household").fetchall()


def _add_household(cluster: Cluster, db: str, name: str) -> None:
    with psycopg.connect(cluster.url(db), autocommit=True) as conn:
        conn.execute("INSERT INTO accounts_household (name) VALUES (%s)", (name,))


@pytest.fixture
def main(cluster: Cluster, make_db: Callable[[], str]) -> str:
    db = make_db()
    migrate(REPO, cluster.url(db))
    _add_household(cluster, db, "Main")
    return db


def test_replaces_the_worktree_database_with_mains(
    cluster: Cluster, main: str, make_db: Callable[[], str]
) -> None:
    current = make_db()
    migrate(REPO, cluster.url(current))
    _add_household(cluster, current, "Worktree")

    reset(cluster, current, disk_migrations(), REPO, main=main)

    assert _households(cluster, current) == [("Main",)]


def test_creates_a_missing_worktree_database(
    cluster: Cluster, main: str, db_name: str
) -> None:
    reset(cluster, db_name, disk_migrations(), REPO, main=main)

    assert _households(cluster, db_name) == [("Main",)]


def test_refuses_mains_own_database(cluster: Cluster, main: str) -> None:
    with pytest.raises(Refusal, match="db-reset runs in linked worktrees"):
        reset(cluster, main, disk_migrations(), REPO, main=main)

    assert _households(cluster, main) == [("Main",)]


def test_leaves_no_database_when_main_has_unknown_migrations(
    cluster: Cluster, main: str, make_db: Callable[[], str]
) -> None:
    current = make_db()
    with psycopg.connect(cluster.url(main), autocommit=True) as conn:
        conn.execute(
            "INSERT INTO django_migrations (app, name, applied)"
            " VALUES ('accounts', '0099_future', now())"
        )

    with pytest.raises(Refusal, match="accounts.0099_future"):
        reset(cluster, current, disk_migrations(), REPO, main=main)

    assert not cluster.exists(current)
