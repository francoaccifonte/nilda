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
        name = f"nilda_t_{uuid.uuid4().hex[:12]}"
        cluster.create(name)
        created.append(name)
        return name

    yield make
    for name in created:
        cluster.drop(name)


@pytest.fixture
def db_name() -> Iterator[str]:
    """An unused database name; dropped after the test if the test created it."""
    name = f"nilda_t_{uuid.uuid4().hex[:12]}"
    yield name
    Cluster.from_url(os.environ["DATABASE_URL"]).drop(name)


@pytest.fixture(autouse=True)
def isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keeps test repositories off the user's git config and gives them an identity."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Devtools Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "devtools@example.com")
