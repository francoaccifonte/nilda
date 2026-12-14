import importlib
import os
from collections.abc import Iterator
from unittest import mock

import pytest

from nilda import settings

DB_URL = "postgres://u:p@db.test:5433/n"


@pytest.fixture(autouse=True)
def restore_settings_module() -> Iterator[None]:
    yield
    importlib.reload(settings)


def load(env: dict[str, str]) -> None:
    with mock.patch.dict(os.environ, env, clear=True):
        importlib.reload(settings)


def test_secret_key_is_required() -> None:
    with pytest.raises(KeyError):
        load({})


def test_database_url_is_required() -> None:
    with pytest.raises(KeyError):
        load({"SECRET_KEY": "k"})


def test_database_url_is_parsed() -> None:
    load({"SECRET_KEY": "k", "DATABASE_URL": DB_URL})

    db = settings.DATABASES["default"]
    assert (db["NAME"], db["USER"], db["HOST"], db["PORT"]) == (
        "n",
        "u",
        "db.test",
        5433,
    )


def test_defaults() -> None:
    load({"SECRET_KEY": "k", "DATABASE_URL": DB_URL})

    assert settings.DEBUG is False
    assert settings.ALLOWED_HOSTS == []
    assert settings.TIME_ZONE == "America/Argentina/Buenos_Aires"
    assert settings.GIT_SHA == "unknown"


def test_parses_env() -> None:
    load(
        {
            "SECRET_KEY": "k",
            "DATABASE_URL": DB_URL,
            "DEBUG": "true",
            "ALLOWED_HOSTS": "a.test,b.test",
        }
    )

    assert settings.DEBUG is True
    assert settings.ALLOWED_HOSTS == ["a.test", "b.test"]


@pytest.mark.parametrize(("debug", "secure"), [("false", True), ("true", False)])
def test_cookies_and_proxy_header_are_secure_unless_debug(
    debug: str, secure: bool
) -> None:
    load({"SECRET_KEY": "k", "DATABASE_URL": DB_URL, "DEBUG": debug})

    assert settings.SESSION_COOKIE_SECURE is secure
    assert settings.CSRF_COOKIE_SECURE is secure
    assert (settings.SECURE_PROXY_SSL_HEADER is not None) is secure
