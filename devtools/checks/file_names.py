"""Fail when a file's public names don't match its file name.

Each checked file must define a public name equal to the file name, and every other
public name must contain it. A Python file may hold at most one framework unit.
"""

import ast
import re
import sys
from pathlib import Path

EXEMPT = {
    "__init__.py",
    "__main__.py",
    "apps.py",
    "conftest.py",
    "manage.py",
    "urls.py",
    "wsgi.py",
}
FRAMEWORK_BASES = {"Model", "AbstractBaseUser", "AbstractUser", "UseCase"}
TS_EXPORT = re.compile(
    r"^export\s+(?:default\s+)?(?:async\s+)?"
    r"(?:function\*?|const|let|class|type|interface|enum)\s+(\w+)",
    re.MULTILINE,
)


def file_names(paths: list[str]) -> list[str]:
    errors = []
    for path in map(Path, paths):
        if _exempt(path):
            continue
        source = path.read_text()
        if path.suffix == ".py":
            names, units = _python_names(source)
        else:
            names, units = TS_EXPORT.findall(source), []
        errors += [f"{path}: {error}" for error in _name_errors(path, names)]
        if len(units) > 1:
            errors.append(f"{path}: {len(units)} framework units ({', '.join(units)})")
    return errors


def _exempt(path: Path) -> bool:
    return (
        path.name in EXEMPT
        or bool({"tests", "migrations"} & set(path.parts))
        or ".test." in path.name
        or path.name.endswith(".d.ts")
    )


def _python_names(source: str) -> tuple[list[str], list[str]]:
    defs = [
        node
        for node in ast.parse(source).body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    ]
    units = [
        node.name
        for node in defs
        if isinstance(node, ast.ClassDef)
        and FRAMEWORK_BASES & {_base_name(base) for base in node.bases}
    ]
    return [node.name for node in defs], units


def _base_name(base: ast.expr) -> str:
    if isinstance(base, ast.Subscript):
        base = base.value
    if isinstance(base, ast.Attribute):
        return base.attr
    return base.id if isinstance(base, ast.Name) else ""


def _name_errors(path: Path, names: list[str]) -> list[str]:
    public = [name for name in names if not name.startswith("_")]
    stem = _normalize(path.name.split(".")[0])
    if not public:
        return []
    if stem not in map(_normalize, public):
        return [f"nothing is named after the file (public: {', '.join(public)})"]
    strays = [name for name in public if stem not in _normalize(name)]
    return (
        [f"names not containing the file name: {', '.join(strays)}"] if strays else []
    )


def _normalize(name: str) -> str:
    return re.sub(r"[_-]", "", name).lower()


if __name__ == "__main__":
    errors = file_names(sys.argv[1:])
    for error in errors:
        print(error)
    sys.exit(bool(errors))
