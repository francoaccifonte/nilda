from django.core.exceptions import ValidationError

from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.domain.food_label import label_errors, per_100_g
from apps.catalog.domain.nutrients import NUTRIENTS
from apps.catalog.models import Food
from shared.use_case import UseCase


class CreateCustomFood(UseCase[Food]):
    """Saves a label (values per `grams` g) as a food of the active household."""

    def __init__(
        self,
        *,
        request: HouseholdRequest,
        name: str,
        grams: float,
        nutrients: dict[str, float | None],
    ) -> None:
        super().__init__()
        self.request = request
        self.name = name
        self.grams = grams
        self.nutrients = nutrients

    def validate(self) -> None:
        if self.request.household is None:
            return self.add_forbidden_error("Choose a household first")
        for error in label_errors(self.name, self.grams, self.nutrients):
            self.add_error(ValidationError(error))

    def _perform(self) -> None:
        household = self.request.household
        assert household is not None
        self.result = Food.objects.create(
            name=self.name.strip(),
            source=Food.Source.CUSTOM,
            household_id=household.id,
            **{n: per_100_g(self.nutrients.get(n), self.grams) for n in NUTRIENTS},
        )
