from apps.catalog.models import Food
from shared.use_case import UseCase


class FoodDetail(UseCase[Food]):
    def __init__(self, *, food_id: int) -> None:
        super().__init__()
        self.food_id = food_id

    def validate(self) -> None:
        if not Food.objects.filter(id=self.food_id, household=None).exists():
            self.add_not_found_error("Not Found")

    def _perform(self) -> None:
        self.result = Food.objects.get(id=self.food_id)
