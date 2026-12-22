from apps.catalog.domain.quantity import Quantity, Unit
from apps.catalog.models import Portion
from apps.catalog.public.dtos import PortionDTO


def portions_of(food_id: int) -> list[PortionDTO]:
    portions = Portion.objects.filter(food_id=food_id)
    return [PortionDTO(p.id, p.description, p.grams) for p in portions]


def grams_of(
    food_id: int, unit: Unit, amount: float, portion_id: int | None
) -> float | None:
    """What `amount` `unit`s of the food weigh; None if the portion isn't the food's."""
    if unit is not Unit.PORTION:
        return Quantity(amount, unit).grams
    portion = (
        Portion.objects.filter(id=portion_id, food_id=food_id).first()
        if portion_id is not None
        else None
    )
    return None if portion is None else Quantity(amount, unit, portion.grams).grams
