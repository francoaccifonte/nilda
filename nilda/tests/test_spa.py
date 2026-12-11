from pathlib import Path

import pytest
from django.test import Client
from django.test.utils import override_settings


@pytest.fixture
def index(tmp_path: Path) -> Path:
    path = tmp_path / "index.html"
    path.write_text("<div id=root></div>")
    return path


def test_root_serves_spa_index(index: Path) -> None:
    with override_settings(SPA_INDEX=index):
        response = Client().get("/")

    assert response.status_code == 200
    assert response["Content-Type"] == "text/html"
    assert response.content == b"<div id=root></div>"


def test_client_routes_serve_spa_index(index: Path) -> None:
    with override_settings(SPA_INDEX=index):
        response = Client().get("/recipes/")

    assert response.content == b"<div id=root></div>"


def test_api_paths_are_not_served_by_spa(index: Path) -> None:
    with override_settings(SPA_INDEX=index):
        response = Client().get("/api/v1/unknown")

    assert response.status_code == 404


def test_spa_rejects_post(index: Path) -> None:
    with override_settings(SPA_INDEX=index):
        assert Client().post("/").status_code == 405


@pytest.mark.django_db
def test_healthz_is_not_shadowed_by_spa(index: Path) -> None:
    with override_settings(SPA_INDEX=index):
        response = Client().get("/healthz")

    assert response.json()["status"] == "ok"
