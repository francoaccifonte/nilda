from apps.journal.domain.line_unit import LineUnit


def portion_error(unit: LineUnit, portion_id: int | None) -> str | None:
    """A line has a portion exactly when its unit is a portion."""
    if unit is LineUnit.PORTION and portion_id is None:
        return "Portion is required for the portion unit"
    if unit is not LineUnit.PORTION and portion_id is not None:
        return "Portion is only allowed with the portion unit"
    return None
