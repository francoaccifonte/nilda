from shared.use_case import UseCase


class Serializer:
    pass


def render_use_case(
    *, use_case: UseCase, serializer: Serializer, args=None, kwargs=None
):
    result = use_case.perform_or_raise(*(args or ()), **(kwargs or {}))

    return serializer.to_json(result)
