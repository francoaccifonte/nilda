from collections.abc import Callable

from devtools.cluster import Cluster
from devtools.generation import cloned_from, generation, set_cloned_from, set_generation


def test_missing_values_count_as_zero(
    cluster: Cluster, make_db: Callable[[], str]
) -> None:
    db = make_db()

    assert generation(cluster, db) == 0
    assert cloned_from(cluster, db) == 0


def test_round_trips(cluster: Cluster, make_db: Callable[[], str]) -> None:
    main, clone = make_db(), make_db()

    set_generation(cluster, main, 4)
    set_cloned_from(cluster, clone, 4)

    assert generation(cluster, main) == 4
    assert cloned_from(cluster, clone) == 4


def test_reads_only_its_own_key(cluster: Cluster, make_db: Callable[[], str]) -> None:
    db = make_db()
    set_generation(cluster, db, 2)

    assert cloned_from(cluster, db) == 0


def test_ignores_unrelated_comments(
    cluster: Cluster, make_db: Callable[[], str]
) -> None:
    db = make_db()
    cluster.set_comment(db, "generation=two")

    assert generation(cluster, db) == 0
