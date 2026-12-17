"""An in-memory stand-in for Cluster, so orchestration tests need no Postgres."""

import copy
from dataclasses import dataclass, field
from pathlib import Path

from devtools.cluster import Cluster
from devtools.migrations_on_disk import Migration


@dataclass
class FakeDb:
    rows: list[str] = field(default_factory=list)
    applied: set[Migration] = field(default_factory=set)
    schema: str = ""
    comment: str = ""


@dataclass(frozen=True)
class FakeCluster(Cluster):
    host: str = "fake"
    port: int = 0
    user: str = "fake"
    dbs: dict[str, FakeDb] = field(default_factory=dict)

    def exists(self, db: str) -> bool:
        return db in self.dbs

    def list_databases(self) -> list[str]:
        return sorted(self.dbs)

    def create(self, db: str) -> None:
        if db in self.dbs:
            raise ValueError(f"database {db} already exists")
        self.dbs[db] = FakeDb()

    def drop(self, db: str) -> None:
        self.dbs.pop(db, None)

    def rename(self, src: str, dst: str) -> None:
        self.dbs[dst] = self.dbs.pop(src)

    def comment(self, db: str) -> str:
        return self.dbs[db].comment if db in self.dbs else ""

    def set_comment(self, db: str, text: str) -> None:
        self.dbs[db].comment = text

    def copy(self, src: str, dst: str) -> None:
        source, target = self.dbs[src], self.dbs[dst]
        target.rows = list(source.rows)
        target.applied = copy.copy(source.applied)
        target.schema = source.schema

    def schema_dump(self, db: str) -> str:
        return self.dbs[db].schema

    def applied_migrations(self, db: str) -> set[Migration]:
        return set(self.dbs[db].applied)


@dataclass
class FakeMigrate:
    """Records migrate calls and applies `migrations` and `schema` to the database."""

    cluster: FakeCluster
    migrations: set[Migration]
    schema: str = "schema"
    calls: list[tuple[Path, str]] = field(default_factory=list)

    def __call__(self, checkout: Path, database_url: str) -> None:
        self.calls.append((checkout, database_url))
        db = self.cluster.dbs[database_url.rsplit("/", 1)[1]]
        db.applied |= self.migrations
        db.schema = self.schema
