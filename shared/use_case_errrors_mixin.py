class NotFoundError(Exception):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.http_code = 404
        

class UseCaseErrorsMixin:
    def add_not_found_error(self, message):
        self._errors.append(NotFoundError(message))
