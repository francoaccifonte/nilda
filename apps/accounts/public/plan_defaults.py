from apps.accounts.domain.plan_defaults import PlanDefaults
from apps.accounts.models import PlanDefaults as PlanDefaultsRow
from apps.accounts.public.dtos import HouseholdDTO, PlanDefaultsDTO


def plan_defaults(household: HouseholdDTO) -> PlanDefaultsDTO:
    row = PlanDefaultsRow.objects.for_household(household).first()
    defaults = (
        PlanDefaults(row.start_weekday, row.length_days, tuple(row.meal_types))
        if row
        else PlanDefaults()
    )
    return PlanDefaultsDTO(
        defaults.start_weekday, defaults.length_days, list(defaults.meal_types)
    )
