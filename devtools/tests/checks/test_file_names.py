from pathlib import Path

import pytest

from devtools.checks.file_names import file_names


@pytest.fixture(autouse=True)
def in_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)


def check(path: str, source: str) -> list[str]:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(source)
    return file_names([path])


def test_main_name_and_names_containing_it_pass() -> None:
    source = "class HouseholdDetail: ...\ndef household_detail_of(): ...\n"
    assert check("app/household_detail.py", source) == []


def test_private_names_and_name_free_files_pass() -> None:
    assert check("app/invite.py", "class Invite: ...\ndef _token(): ...\n") == []
    assert check("app/settings.py", "DEBUG = True\n") == []


def test_file_without_a_name_matching_it_fails() -> None:
    assert check("app/services.py", "def sign_up(): ...\ndef log_in(): ...\n") == [
        "app/services.py: nothing is named after the file (public: sign_up, log_in)"
    ]


def test_names_not_containing_the_file_name_fail() -> None:
    assert check("app/invite.py", "class Invite: ...\nclass Member: ...\n") == [
        "app/invite.py: names not containing the file name: Member"
    ]


def test_two_framework_units_fail() -> None:
    source = (
        "class Household(models.Model): ...\nclass HouseholdMember(UseCase[int]): ...\n"
    )
    assert check("app/household.py", source) == [
        "app/household.py: 2 framework units (Household, HouseholdMember)"
    ]


def test_typescript_exports_are_checked() -> None:
    assert check("src/Tabs.tsx", "export default function Tabs() {}\n") == []
    assert check("src/api/auth.ts", "export async function logIn() {}\n") == [
        "src/api/auth.ts: nothing is named after the file (public: logIn)"
    ]


@pytest.mark.parametrize(
    "path", ["app/__init__.py", "app/tests/test_x.py", "app/migrations/0001.py"]
)
def test_exempt_files_are_skipped(path: str) -> None:
    assert check(path, "def anything(): ...\n") == []
