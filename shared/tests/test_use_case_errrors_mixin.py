from shared.use_case_errrors_mixin import (
    ConflictError,
    NotFoundError,
    UseCaseErrorsMixin,
)


class Errors(UseCaseErrorsMixin):
    def __init__(self) -> None:
        self._errors = []


def test_a_not_found_error_carries_404() -> None:
    errors = Errors()

    errors.add_not_found_error("gone")

    [error] = errors._errors
    assert isinstance(error, NotFoundError)
    assert (str(error), error.http_code) == ("gone", 404)


def test_a_conflict_error_carries_409() -> None:
    errors = Errors()

    errors.add_conflict_error("taken")

    [error] = errors._errors
    assert isinstance(error, ConflictError)
    assert (str(error), error.http_code) == ("taken", 409)
