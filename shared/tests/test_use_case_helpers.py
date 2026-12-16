import pytest
from django.core.exceptions import ValidationError
from ninja.errors import HttpError

from shared.use_case import UseCase
from shared.use_case_helpers import render_use_case


class Echo(UseCase[str]):
    def __init__(self, value: str, *, error: Exception | None = None) -> None:
        super().__init__()
        self.value = value
        self.error = error

    def _perform(self) -> None:
        if self.error is not None:
            return self.add_error(self.error)
        self.result = self.value


def test_returns_the_result() -> None:
    assert render_use_case(Echo, "hi") == "hi"


def test_raises_the_errors_http_code() -> None:
    use_case = Echo("hi")
    use_case.add_not_found_error("gone")

    with pytest.raises(HttpError) as raised:
        render_use_case(Echo, "hi", error=use_case.errors[0])

    assert (raised.value.status_code, raised.value.message) == (404, "gone")


def test_an_error_without_a_code_is_500() -> None:
    with pytest.raises(HttpError) as raised:
        render_use_case(Echo, "hi", error=RuntimeError("boom"))

    assert (raised.value.status_code, raised.value.message) == (500, "boom")


def test_a_validation_error_is_422() -> None:
    error = ValidationError(["too short", "too common"])

    with pytest.raises(HttpError) as raised:
        render_use_case(Echo, "hi", error=error)

    assert raised.value.status_code == 422
    assert raised.value.message == "too short too common"


# Checked by mypy: strict mode reports an ignore that suppresses nothing.
def test_checks_the_parameters_of_init() -> None:
    with pytest.raises(TypeError):
        render_use_case(Echo, valeu="hi")  # type: ignore[call-arg]
