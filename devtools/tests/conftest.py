import os
import uuid
from collections.abc import Callable, Iterator

import pytest

from devtools.cluster import Cluster


@pytest.fixture
def cluster() -> Cluster:
    return Cluster.from_url(os.environ["DATABASE_URL"])


@pytest.fixture
def make_db(cluster: Cluster) -> Iterator[Callable[[], str]]:
    """Creates throwaway databases and drops them after the test."""
    created: list[str] = []

    def make() -> str:
        name = _unique_name()
        cluster.create(name)
        created.append(name)
        return name

    yield make
    for name in created:
        cluster.drop(name)


@pytest.fixture
def db_name(cluster: Cluster) -> Iterator[str]:
    """An unused database name; dropped after the test if the test created it."""
    name = _unique_name()
    yield name
    cluster.drop(name)


def _unique_name() -> str:
    return f"nilda_t_{uuid.uuid4().hex[:12]}"
