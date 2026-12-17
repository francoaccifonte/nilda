from devtools.generation import cloned_from, generation, set_cloned_from, set_generation
from devtools.tests.fake_cluster import FakeCluster, FakeDb


def _cluster() -> FakeCluster:
    return FakeCluster(dbs={"main": FakeDb(), "clone": FakeDb()})


def test_missing_values_count_as_zero() -> None:
    cluster = _cluster()

    assert generation(cluster, "main") == 0
    assert cloned_from(cluster, "main") == 0


def test_round_trips() -> None:
    cluster = _cluster()

    set_generation(cluster, "main", 4)
    set_cloned_from(cluster, "clone", 4)

    assert generation(cluster, "main") == 4
    assert cloned_from(cluster, "clone") == 4


def test_reads_only_its_own_key() -> None:
    cluster = _cluster()
    set_generation(cluster, "main", 2)

    assert cloned_from(cluster, "main") == 0


def test_ignores_unrelated_comments() -> None:
    cluster = _cluster()
    cluster.set_comment("main", "generation=two")

    assert generation(cluster, "main") == 0
