"""A custom food as read from a package label: values per `grams` g."""


def label_errors(
    name: str, grams: float, nutrients: dict[str, float | None]
) -> list[str]:
    errors = []
    if not name.strip():
        errors.append("Name is required")
    if grams <= 0:
        errors.append("Grams must be more than 0")
    if any(value is not None and value < 0 for value in nutrients.values()):
        errors.append("Nutrients can't be negative")
    return errors


def per_100_g(value: float | None, grams: float) -> float | None:
    return None if value is None else value * 100 / grams
