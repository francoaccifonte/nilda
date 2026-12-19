from pathlib import Path

import pytest

from devtools.checks.mirrored_tests import mirrored_tests


@pytest.fixture(autouse=True)
def in_tmp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)


def write(path: str, source: str = "def f(): ...\n") -> str:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(source)
    return path


@pytest.mark.parametrize(
    ("source", "test"),
    [
        ("apps/accounts/views/me.py", "apps/accounts/tests/views/test_me.py"),
        ("nilda/health.py", "nilda/tests/test_health.py"),
        ("web/src/components/Tabs.tsx", "web/src/components/Tabs.test.tsx"),
        ("web/src/auth/context.ts", "web/src/auth/context.test.ts"),
        ("web/src/auth/context.ts", "web/src/auth/context.test.tsx"),
    ],
)
def test_file_with_its_mirrored_test_passes(source: str, test: str) -> None:
    write(test)
    assert mirrored_tests([write(source)]) == []


def test_file_without_its_mirrored_test_fails() -> None:
    assert mirrored_tests([write("devtools/clone.py")]) == [
        "devtools/clone.py: missing devtools/tests/test_clone.py"
    ]


def test_python_file_without_functions_is_exempt() -> None:
    assert mirrored_tests([write("nilda/dto.py", "class Dto:\n    id: int\n")]) == []


@pytest.mark.parametrize(
    "path",
    ["manage.py", "nilda/wsgi.py", "nilda/tests/test_x.py", "web/src/main.tsx"],
)
def test_exempt_files_are_skipped(path: str) -> None:
    assert mirrored_tests([write(path)]) == []
