import pytest
from pytest_django.fixtures import Settings

# pytest only allows `pytest_plugins` in the root conftest.
pytest_plugins = ["apps.accounts.public.testing"]


@pytest.fixture(autouse=True)
def _fast_password_hashing(settings: Settings) -> None:
    """The default hasher is slow by design: ~75 ms per user created or logged in."""
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
