from devtools.migrations_on_disk import disk_migrations, unknown


def test_disk_migrations_include_project_and_django_apps() -> None:
    disk = disk_migrations()

    assert ("accounts", "0001_initial") in disk
    assert ("auth", "0001_initial") in disk


def test_unknown_is_empty_when_everything_is_on_disk() -> None:
    assert unknown({("accounts", "0001_initial")}, {("accounts", "0001_initial")}) == []


def test_unknown_lists_sorted_labels() -> None:
    applied = {("b", "0002_x"), ("accounts", "0001_initial"), ("a", "0009_y")}

    assert unknown(applied, {("accounts", "0001_initial")}) == ["a.0009_y", "b.0002_x"]
