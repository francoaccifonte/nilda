import os
import subprocess
from collections.abc import Callable
from pathlib import Path

Migrate = Callable[[Path, str], None]


def migrate(checkout: Path, database_url: str) -> None:
    """Apply a checkout's migrations to a database, in that checkout's environment."""
    subprocess.run(
        ["uv", "run", "--directory", str(checkout), "python", "manage.py", "migrate"]
        + ["--noinput", "--skip-checks", "-v", "0"],
        check=True,
        env={**os.environ, "DATABASE_URL": database_url},
    )
