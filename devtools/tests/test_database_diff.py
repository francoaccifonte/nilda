from devtools.database_diff import database_diff
from devtools.tests.fake_cluster import FakeCluster, FakeDb


def test_equal_databases() -> None:
    db = FakeDb(applied={("x", "1")}, schema="CREATE TABLE t (v int);\n")
    cluster = FakeCluster(
        dbs={"a": db, "b": FakeDb(applied={("x", "1")}, schema=db.schema)}
    )

    assert database_diff(cluster, "a", "b") == ""


def test_lists_migrations_applied_on_one_side() -> None:
    cluster = FakeCluster(
        dbs={"a": FakeDb(applied={("x", "1")}), "b": FakeDb(applied={("x", "2")})}
    )

    assert database_diff(cluster, "a", "b") == "only in a: x.1\nonly in b: x.2\n"


def test_shows_schema_differences() -> None:
    cluster = FakeCluster(
        dbs={
            "a": FakeDb(schema="CREATE TABLE t (\n    v int\n);\n"),
            "b": FakeDb(schema="CREATE TABLE t (\n    v int,\n    extra text\n);\n"),
        }
    )

    diff = database_diff(cluster, "a", "b")

    assert "only in" not in diff
    assert "+    extra text\n" in diff
