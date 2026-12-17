import subprocess
from dataclasses import dataclass
from typing import Self

import dj_database_url
import psycopg
from psycopg import sql

# pg_dump 18 adds a random \restrict key to each dump; a fixed key keeps dumps equal.
RESTRICT_KEY = "nilda"
DUMP_FLAGS = ["--no-owner", "--no-privileges", f"--restrict-key={RESTRICT_KEY}"]


@dataclass(frozen=True)
class Cluster:
    host: str
    port: int
    user: str

    @classmethod
    def from_url(cls, url: str) -> Self:
        config = dj_database_url.parse(url)
        return cls(str(config["HOST"]), int(config["PORT"]), str(config["USER"]))

    def url(self, db: str) -> str:
        return f"postgres://{self.user}@{self.host}:{self.port}/{db}"

    def exists(self, db: str) -> bool:
        return db in self.list_databases()

    def list_databases(self) -> list[str]:
        with self._connect("postgres") as conn:
            rows = conn.execute(
                "SELECT datname FROM pg_database WHERE NOT datistemplate"
            )
            return sorted(row[0] for row in rows)

    def create(self, db: str) -> None:
        self._admin(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db)))

    def drop(self, db: str) -> None:
        self._admin(
            sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(
                sql.Identifier(db)
            )
        )

    def rename(self, src: str, dst: str) -> None:
        self._terminate_connections(src)
        self._admin(
            sql.SQL("ALTER DATABASE {} RENAME TO {}").format(
                sql.Identifier(src), sql.Identifier(dst)
            )
        )

    def _terminate_connections(self, db: str) -> None:
        with self._connect("postgres") as conn:
            conn.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity"
                " WHERE datname = %s AND pid <> pg_backend_pid()",
                (db,),
            )

    def comment(self, db: str) -> str:
        with self._connect("postgres") as conn:
            row = conn.execute(
                "SELECT shobj_description(oid, 'pg_database') FROM pg_database"
                " WHERE datname = %s",
                (db,),
            ).fetchone()
        return (row[0] if row else None) or ""

    def set_comment(self, db: str, text: str) -> None:
        self._admin(
            sql.SQL("COMMENT ON DATABASE {} IS {}").format(
                sql.Identifier(db), sql.Literal(text)
            )
        )

    def copy(self, src: str, dst: str) -> None:
        """Restore a dump of src into dst, which must exist and be empty."""
        dump = subprocess.Popen(
            ["pg_dump", *DUMP_FLAGS, *self._client_args(src)], stdout=subprocess.PIPE
        )
        restore = subprocess.run(
            ["psql", "-q", "-v", "ON_ERROR_STOP=1", *self._client_args(dst)],
            stdin=dump.stdout,
            stdout=subprocess.DEVNULL,
        )
        if dump.stdout:
            dump.stdout.close()
        if dump.wait() != 0 or restore.returncode != 0:
            raise RuntimeError(f"Copying database {src} into {dst} failed")

    def schema_dump(self, db: str) -> str:
        return subprocess.run(
            ["pg_dump", "--schema-only", *DUMP_FLAGS, *self._client_args(db)],
            check=True,
            capture_output=True,
            text=True,
        ).stdout

    def applied_migrations(self, db: str) -> set[tuple[str, str]]:
        with self._connect(db) as conn:
            table = conn.execute("SELECT to_regclass('django_migrations')").fetchone()
            if not table or table[0] is None:
                return set()
            rows = conn.execute("SELECT app, name FROM django_migrations")
            return {(app, name) for app, name in rows}

    def _admin(self, statement: sql.Composed) -> None:
        with self._connect("postgres") as conn:
            conn.execute(statement)

    def _connect(self, db: str) -> psycopg.Connection[tuple[str, ...]]:
        return psycopg.connect(
            host=self.host, port=self.port, user=self.user, dbname=db, autocommit=True
        )

    def _client_args(self, db: str) -> list[str]:
        return ["-h", self.host, "-p", str(self.port), "-U", self.user, "-d", db]
