class UnauthorizedError(Exception):
    http_code = 401


class ForbiddenError(Exception):
    http_code = 403


class NotFoundError(Exception):
    http_code = 404


class ConflictError(Exception):
    http_code = 409


class UseCaseErrorsMixin:
    _errors: list[Exception]

    def add_unauthorized_error(self, message: str) -> None:
        self._errors.append(UnauthorizedError(message))

    def add_forbidden_error(self, message: str) -> None:
        self._errors.append(ForbiddenError(message))

    def add_not_found_error(self, message: str) -> None:
        self._errors.append(NotFoundError(message))

    def add_conflict_error(self, message: str) -> None:
        self._errors.append(ConflictError(message))
