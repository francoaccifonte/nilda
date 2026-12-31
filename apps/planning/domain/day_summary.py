"""What each person eats on a planned day."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, timedelta

from apps.catalog.public.macros import MACROS, sum_known


@dataclass(frozen=True)
class Nutrition:
    """One person's macros; None when unknown."""

    kcal: float | None
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None
    # Some macro is unknown, or the meal is only a note.
    incomplete: bool


# A note-only meal: nothing is known.
UNKNOWN = Nutrition(None, None, None, None, incomplete=True)


def of_food(per_100_g: Mapping[str, float | None], grams: float) -> Nutrition:
    values = {m: per_100_g[m] for m in MACROS}
    return Nutrition(
        **{m: None if v is None else v * grams / 100 for m, v in values.items()},
        incomplete=None in values.values(),
    )


def of_serving(per_serving: Mapping[str, float | None], incomplete: bool) -> Nutrition:
    values = {m: per_serving[m] for m in MACROS}
    return Nutrition(**values, incomplete=incomplete or None in values.values())


@dataclass(frozen=True)
class DaySummary:
    date: date
    kcal: float | None
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None
    incomplete: bool


def day_summaries(
    start: date, end: date, meals: Iterable[tuple[date, Nutrition]]
) -> list[DaySummary]:
    """Per person, each date from `start` to `end`: the sum of its meals' known
    macros (0 without meals; None when meals but none knows it)."""
    by_day: dict[date, list[Nutrition]] = {}
    for day, nutrition in meals:
        by_day.setdefault(day, []).append(nutrition)
    summaries = []
    for n in range((end - start).days + 1):
        day = start + timedelta(days=n)
        parts = by_day.get(day, [])
        sums = {m: sum_known([getattr(p, m) for p in parts]) for m in MACROS}
        incomplete = any(p.incomplete for p in parts)
        summaries.append(DaySummary(day, **sums, incomplete=incomplete))
    return summaries
