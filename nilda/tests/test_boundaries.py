import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def project(tmp_path: Path) -> Path:
    shutil.copy(ROOT / "tach.toml", tmp_path / "tach.toml")
    for pkg in ("nilda", "apps", "apps/accounts", "apps/accounts/public"):
        (tmp_path / pkg).mkdir(parents=True, exist_ok=True)
        (tmp_path / pkg / "__init__.py").touch()
    (tmp_path / "apps/accounts/models.py").touch()
    return tmp_path


def tach_check(cwd: Path) -> subprocess.CompletedProcess[str]:
    tach = Path(sys.executable).parent / "tach"
    return subprocess.run([tach, "check"], cwd=cwd, capture_output=True, text=True)


def test_importing_another_apps_public_module_passes(project: Path) -> None:
    (project / "nilda/x.py").write_text("import apps.accounts.public\n")
    assert tach_check(project).returncode == 0


def test_importing_another_apps_non_public_module_fails(project: Path) -> None:
    (project / "nilda/x.py").write_text("import apps.accounts.models\n")
    result = tach_check(project)
    assert result.returncode != 0
    assert "apps.accounts.models" in result.stdout + result.stderr
