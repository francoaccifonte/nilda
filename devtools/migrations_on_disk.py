from collections.abc import Iterable

Migration = tuple[str, str]


def disk_migrations() -> set[Migration]:
    """The migrations this checkout's code defines; needs Django to be set up."""
    from django.db.migrations.loader import MigrationLoader

    return set(MigrationLoader(None, ignore_no_migrations=True).disk_migrations)


def unknown(applied: Iterable[Migration], disk: set[Migration]) -> list[str]:
    """Applied migrations that the code does not define, as sorted app.name labels."""
    return sorted(f"{app}.{name}" for app, name in applied if (app, name) not in disk)
