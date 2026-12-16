from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any, cast

from shared.use_case_errrors_mixin import UseCaseErrorsMixin


class UseCase[R](UseCaseErrorsMixin, ABC):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self._errors: list[Exception] = []
        self._result: R | None = None

    # Typing `cls` as a Callable makes type checkers verify `__init__`'s parameters.
    @classmethod
    def perform_or_raise[**P, U: "UseCase[Any]"](
        cls: Callable[P, U], /, *args: P.args, **kwargs: P.kwargs
    ) -> U:
        use_case = cls(*args, **kwargs)
        use_case.validate()
        if not use_case.is_valid():
            raise use_case._errors[0]

        use_case._perform()

        if not use_case.is_valid():
            raise use_case._errors[0]
        return use_case

    @classmethod
    def perform[**P, U: "UseCase[Any]"](
        cls: Callable[P, U], /, *args: P.args, **kwargs: P.kwargs
    ) -> U:
        use_case = cls(*args, **kwargs)
        use_case.validate()
        if not use_case.is_valid():
            return use_case

        use_case._perform()
        return use_case

    @abstractmethod
    def _perform(self) -> None:
        pass

    def is_valid(self) -> bool:
        return len(self._errors) == 0

    def validate(self) -> None:  # noqa: B027
        pass

    @property
    def result(self) -> R | None:
        return self._result

    @result.setter
    def result(self, value: R | None) -> None:
        self._result = value

    @property
    def errors(self) -> list[Exception]:
        if not hasattr(self, "_errors"):
            self._errors = []
        return self._errors

    def add_error(self, error: str | Exception) -> None:
        if isinstance(error, str):
            error = UseCase.Error(error)
        if not isinstance(error, Exception):
            raise TypeError(
                f"error must be str or Exception, got {type(error).__name__}"
            )
        self._errors.append(error)

    def add_errors(self, errors: list[Exception]) -> None:
        self._errors += errors

    def chain[**P, U: "UseCase[Any]"](
        self, use_case: Callable[P, U], /, *args: P.args, **kwargs: P.kwargs
    ) -> U:
        """Performs `use_case` and takes on its errors."""
        child: U = cast(Any, use_case).perform(*args, **kwargs)
        self.add_errors(child.errors)
        return child

    class Error(Exception):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, **kwargs)
            self.http_code = 500
