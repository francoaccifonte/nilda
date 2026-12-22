"""A custom food as read from a package label: values per `grams` g."""

from math import isfinite

MAX_NAME_LENGTH = 200


def label_errors(
    name: str, grams: float, nutrients: dict[str, float | None]
) -> list[str]:
    errors = []
    if not name.strip():
        errors.append("Name is required")
    if len(name.strip()) > MAX_NAME_LENGTH:
        errors.append(f"Name can't be longer than {MAX_NAME_LENGTH} characters")
    if not isfinite(grams):
        errors.append("Grams must be a finite number")
    elif grams <= 0:
        errors.append("Grams must be more than 0")
    values = [value for value in nutrients.values() if value is not None]
    # A tiny `grams` can scale a finite value past the largest float.
    scaled = [per_100_g(v, grams) or 0 for v in values] if grams > 0 else []
    if not all(isfinite(value) for value in values + scaled):
        errors.append("Nutrients must be finite numbers")
    elif any(value < 0 for value in values):
        errors.append("Nutrients can't be negative")
    return errors


def per_100_g(value: float | None, grams: float) -> float | None:
    return None if value is None else value * 100 / grams
