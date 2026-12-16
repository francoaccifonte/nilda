import pytest
from django.test import Client


@pytest.fixture
def client() -> Client:
    client = Client(enforce_csrf_checks=True)
    assert client.get("/api/v1/auth/csrf").status_code == 204
    return client
