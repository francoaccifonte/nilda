from collections.abc import Callable

import psycopg

from devtools.cluster import Cluster
from devtools.database_diff import database_diff


def _execute(cluster: Cluster, db: str, statement: str) -> None:
    with psycopg.connect(cluster.url(db), autocommit=True) as conn:
        conn.execute(statement.encode())


MIGRATIONS = "CREATE TABLE django_migrations (app text, name text);"


def test_equal_databases(cluster: Cluster, make_db: Callable[[], str]) -> None:
    a, b = make_db(), make_db()
    for db in (a, b):
        _execute(
            cluster, db, MIGRATIONS + "INSERT INTO django_migrations VALUES ('x', '1')"
        )

    assert database_diff(cluster, a, b) == ""


def test_lists_migrations_applied_on_one_side(
    cluster: Cluster, make_db: Callable[[], str]
) -> None:
    a, b = make_db(), make_db()
    _execute(cluster, a, MIGRATIONS + "INSERT INTO django_migrations VALUES ('x', '1')")
    _execute(cluster, b, MIGRATIONS + "INSERT INTO django_migrations VALUES ('x', '2')")

    diff = database_diff(cluster, a, b)

    assert f"only in {a}: x.1\n" in diff
    assert f"only in {b}: x.2\n" in diff


def test_shows_schema_differences(cluster: Cluster, make_db: Callable[[], str]) -> None:
    a, b = make_db(), make_db()
    _execute(cluster, a, MIGRATIONS + "CREATE TABLE t (v int)")
    _execute(cluster, b, MIGRATIONS + "CREATE TABLE t (v int, extra text)")

    diff = database_diff(cluster, a, b)

    assert "only in" not in diff
    assert "+    extra text" in diff
