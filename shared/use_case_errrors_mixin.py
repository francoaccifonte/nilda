class NotFoundError(Exception):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.http_code = 404


class ConflictError(Exception):
    http_code = 409


class UseCaseErrorsMixin:
    def add_not_found_error(self, message):
        self._errors.append(NotFoundError(message))

    def add_conflict_error(self, message):
        self._errors.append(ConflictError(message))
