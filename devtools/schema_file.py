"""The committed dump of the schema the migrations produce, like Rails' schema.rb."""

import uuid
from pathlib import Path

from devtools.cluster import Cluster
from devtools.migrate import Migrate, migrate

REPO = Path(__file__).resolve().parent.parent
SCHEMA_FILE = REPO / "db" / "schema.sql"


def regenerate(
    cluster: Cluster,
    path: Path = SCHEMA_FILE,
    checkout: Path = REPO,
    migrate: Migrate = migrate,
) -> None:
    """Migrate a throwaway database from scratch and write its schema to path."""
    db = f"nilda_schema_{uuid.uuid4().hex[:12]}"
    cluster.create(db)
    try:
        migrate(checkout, cluster.url(db))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(cluster.schema_dump(db))
    finally:
        cluster.drop(db)
