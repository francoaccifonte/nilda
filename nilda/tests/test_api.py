from django.test import Client


def test_accounts_router_is_mounted_under_api_v1() -> None:
    assert Client().get("/api/v1/auth/me").status_code == 401
