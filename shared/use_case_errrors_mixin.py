class NotFoundError(Exception):
    http_code = 404


class ConflictError(Exception):
    http_code = 409


class UseCaseErrorsMixin:
    _errors: list[Exception]

    def add_not_found_error(self, message: str) -> None:
        self._errors.append(NotFoundError(message))

    def add_conflict_error(self, message: str) -> None:
        self._errors.append(ConflictError(message))
