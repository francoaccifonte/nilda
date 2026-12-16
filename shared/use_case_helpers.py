from collections.abc import Callable
from typing import Any, cast

from django.core.exceptions import ValidationError
from ninja.errors import HttpError

from shared.use_case import UseCase


def render_use_case[**P, R](
    use_case: Callable[P, UseCase[R]], /, *args: P.args, **kwargs: P.kwargs
) -> R | None:
    """Runs `use_case` and returns its result, or raises its first error as HTTP.

    ninja answers an HttpError with `{"detail": message}` and the error's status,
    without checking the route's `response=` schemas.
    """
    use_case_run: UseCase[R] = cast(Any, use_case).perform(*args, **kwargs)
    if use_case_run.is_valid():
        return use_case_run.result

    error = use_case_run.errors[0]
    if isinstance(error, ValidationError):
        raise HttpError(422, " ".join(error.messages)) from error
    raise HttpError(getattr(error, "http_code", 500), str(error)) from error
