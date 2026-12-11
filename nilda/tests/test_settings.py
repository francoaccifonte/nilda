import importlib
import os
from collections.abc import Iterator
from unittest import mock

import pytest

from nilda import settings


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


def test_defaults() -> None:
    load({"SECRET_KEY": "k"})

    assert settings.DEBUG is False
    assert settings.ALLOWED_HOSTS == []
    assert settings.TIME_ZONE == "America/Argentina/Buenos_Aires"
    assert settings.GIT_SHA == "unknown"


def test_parses_env() -> None:
    load({"SECRET_KEY": "k", "DEBUG": "true", "ALLOWED_HOSTS": "a.test,b.test"})

    assert settings.DEBUG is True
    assert settings.ALLOWED_HOSTS == ["a.test", "b.test"]
