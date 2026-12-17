from collections.abc import Callable

import psycopg
import pytest

from devtools.cluster import Cluster


def _execute(cluster: Cluster, db: str, statement: str) -> None:
    with psycopg.connect(cluster.url(db), autocommit=True) as conn:
        conn.execute(statement.encode())


def test_from_url_reads_host_port_and_user() -> None:
    cluster = Cluster.from_url("postgres://nilda@db.local:6543/nilda_x")

    assert cluster == Cluster("db.local", 6543, "nilda")
    assert cluster.url("other") == "postgres://nilda@db.local:6543/other"


def test_create_and_drop(cluster: Cluster, db_name: str) -> None:
    cluster.create(db_name)
    assert cluster.exists(db_name)

    cluster.drop(db_name)
    assert not cluster.exists(db_name)


def test_drop_ignores_a_missing_database(cluster: Cluster, db_name: str) -> None:
    cluster.drop(db_name)

    assert not cluster.exists(db_name)


def test_drop_ends_open_connections(cluster: Cluster, db_name: str) -> None:
    cluster.create(db_name)
    with psycopg.connect(cluster.url(db_name)):
        cluster.drop(db_name)

    assert not cluster.exists(db_name)


def test_create_fails_when_the_database_exists(
    cluster: Cluster, make_db: Callable[[], str]
) -> None:
    db = make_db()

    with pytest.raises(psycopg.errors.DuplicateDatabase):
        cluster.create(db)


def test_rename_ends_open_connections(
    cluster: Cluster, make_db: Callable[[], str], db_name: str
) -> None:
    src = make_db()
    with psycopg.connect(cluster.url(src), autocommit=True):
        cluster.rename(src, db_name)

    assert cluster.exists(db_name)
    assert not cluster.exists(src)


def test_comment_round_trips(cluster: Cluster, make_db: Callable[[], str]) -> None:
    db = make_db()
    assert cluster.comment(db) == ""

    cluster.set_comment(db, "generation=3")

    assert cluster.comment(db) == "generation=3"


def test_comment_of_a_missing_database_is_empty(cluster: Cluster, db_name: str) -> None:
    assert cluster.comment(db_name) == ""


def test_copy_restores_data(cluster: Cluster, make_db: Callable[[], str]) -> None:
    src, dst = make_db(), make_db()
    _execute(cluster, src, "CREATE TABLE t (v int); INSERT INTO t VALUES (7)")

    cluster.copy(src, dst)

    with psycopg.connect(cluster.url(dst)) as conn:
        assert conn.execute("SELECT v FROM t").fetchall() == [(7,)]


def test_copy_fails_when_the_target_has_conflicting_objects(
    cluster: Cluster, make_db: Callable[[], str]
) -> None:
    src, dst = make_db(), make_db()
    _execute(cluster, src, "CREATE TABLE t (v int)")
    _execute(cluster, dst, "CREATE TABLE t (v int)")

    with pytest.raises(RuntimeError, match=f"Copying database {src} into {dst} failed"):
        cluster.copy(src, dst)


def test_schema_dump_is_deterministic_and_has_no_data(
    cluster: Cluster, make_db: Callable[[], str]
) -> None:
    a, b = make_db(), make_db()
    for db in (a, b):
        _execute(cluster, db, "CREATE TABLE t (v int); INSERT INTO t VALUES (7)")

    dump = cluster.schema_dump(a)

    assert dump == cluster.schema_dump(b)
    assert "CREATE TABLE public.t" in dump
    assert "COPY" not in dump


def test_applied_migrations_of_an_empty_database(
    cluster: Cluster, make_db: Callable[[], str]
) -> None:
    assert cluster.applied_migrations(make_db()) == set()


def test_applied_migrations_reads_django_migrations(
    cluster: Cluster, make_db: Callable[[], str]
) -> None:
    db = make_db()
    _execute(
        cluster,
        db,
        "CREATE TABLE django_migrations (app text, name text);"
        "INSERT INTO django_migrations VALUES ('accounts', '0001_initial')",
    )

    assert cluster.applied_migrations(db) == {("accounts", "0001_initial")}
