"""Fail when a source file has no mirrored test file.

`apps/<app>/a/b.py` needs `apps/<app>/tests/a/test_b.py`; `<package>/a.py` needs
`<package>/tests/test_a.py`; `Foo.ts(x)` needs `Foo.test.ts(x)` beside it. Python files
without any function have no behaviour to test and are exempt.
"""

import ast
import sys
from pathlib import Path

EXEMPT = {
    "__init__.py",
    "__main__.py",
    "apps.py",
    "urls.py",
    "wsgi.py",
    "main.tsx",
    "test-setup.ts",
    "test-utils.tsx",
}


def mirrored_tests(paths: list[str]) -> list[str]:
    missing = []
    for path in map(Path, paths):
        if not _exempt(path) and not any(test.exists() for test in _tests(path)):
            missing.append(f"{path}: missing {_tests(path)[0]}")
    return missing


def _exempt(path: Path) -> bool:
    return (
        len(path.parts) == 1
        or path.name in EXEMPT
        or bool({"tests", "migrations"} & set(path.parts))
        or ".test." in path.name
        or path.name.endswith(".d.ts")
        or (path.suffix == ".py" and not _has_function(path))
    )


def _has_function(path: Path) -> bool:
    return any(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        for node in ast.walk(ast.parse(path.read_text()))
    )


def _tests(path: Path) -> list[Path]:
    if path.suffix != ".py":
        # A test of a .ts file can need JSX.
        return [path.with_suffix(f".test{path.suffix}"), path.with_suffix(".test.tsx")]
    root = 2 if path.parts[0] == "apps" else 1
    parts = path.parts
    return [Path(*parts[:root], "tests", *parts[root:-1], f"test_{path.name}")]


if __name__ == "__main__":
    missing = mirrored_tests(sys.argv[1:])
    for line in missing:
        print(line)
    sys.exit(bool(missing))
