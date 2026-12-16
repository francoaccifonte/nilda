from unittest import mock

import pytest
from django.db import DatabaseError

from apps.accounts.models import User
from apps.accounts.use_cases.set_language import SetLanguage

pytestmark = pytest.mark.django_db


def test_the_language_is_persisted() -> None:
    user = User.objects.create_user("ana@example.com")

    use_case = SetLanguage.perform(user=user, language="es-AR")

    assert use_case.is_valid()
    assert User.objects.get().language == "es-AR"


def test_only_the_language_is_saved() -> None:
    user = User.objects.create_user("ana@example.com")
    user.email = "bob@example.com"

    SetLanguage.perform(user=user, language="es-AR")

    assert User.objects.get().email == "ana@example.com"


def test_errors_while_saving_propagate() -> None:
    user = User.objects.create_user("ana@example.com")

    with mock.patch.object(User, "save", side_effect=DatabaseError("boom")):
        with pytest.raises(DatabaseError, match="boom"):
            SetLanguage.perform(user=user, language="es-AR")

    assert User.objects.get().language == "en"
