from typing import Any

from ninja import Status

from shared.use_case import UseCase


def render_use_case[R](
    use_case: type[UseCase[R]], /, *args: Any, status: int = 200, **kwargs: Any
) -> Status[R | None]:
    """Runs `use_case`; ninja serializes its result with the route's response schema."""
    return Status(status, use_case.perform_or_raise(*args, **kwargs).result)
