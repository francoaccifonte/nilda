from django.core.exceptions import ValidationError

from apps.accounts.public.tenancy import HouseholdRequest
from apps.catalog.domain.food_label import label_errors, per_100_g
from apps.catalog.domain.nutrients import NUTRIENTS
from apps.catalog.models import Food
from shared.use_case import UseCase


class UpdateCustomFood(UseCase[Food]):
    """Any member may edit the household's custom foods; curated foods are read-only."""

    def __init__(
        self,
        *,
        request: HouseholdRequest,
        food_id: int,
        name: str,
        grams: float,
        nutrients: dict[str, float | None],
    ) -> None:
        super().__init__()
        self.request = request
        self.food_id = food_id
        self.name = name
        self.grams = grams
        self.nutrients = nutrients

    def validate(self) -> None:
        food = (
            Food.objects.visible_to(self.request.household)
            .filter(id=self.food_id)
            .first()
        )
        if food is None:
            return self.add_not_found_error("Not Found")
        if food.source != Food.Source.CUSTOM:
            return self.add_forbidden_error("Curated foods can't be edited")
        for error in label_errors(self.name, self.grams, self.nutrients):
            self.add_error(ValidationError(error))

    def _perform(self) -> None:
        food = Food.objects.get(id=self.food_id)
        food.name = self.name.strip()
        # The label replaces every value: a nutrient left out becomes unknown.
        for nutrient in NUTRIENTS:
            setattr(food, nutrient, per_100_g(self.nutrients.get(nutrient), self.grams))
        food.save()
        self.result = food
