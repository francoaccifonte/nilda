from django.test import Client
from django.test.utils import override_settings


@override_settings(GIT_SHA="abc1234")
def test_healthz_returns_status_and_version() -> None:
    response = Client().get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "abc1234"}


def test_healthz_rejects_post() -> None:
    assert Client().post("/healthz").status_code == 405
