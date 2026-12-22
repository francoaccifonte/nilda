from math import isfinite


def amount_error(grams: float) -> str | None:
    if not isfinite(grams):
        return "Amount must be a finite number"
    if grams <= 0:
        return "Amount must be more than 0"
    return None
