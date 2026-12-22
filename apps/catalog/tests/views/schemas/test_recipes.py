from apps.catalog.domain.quantity import Unit
from apps.catalog.domain.recipe import IngredientDraft, RecipeDraft
from apps.catalog.views.schemas.recipes import RecipeIn


def test_a_body_becomes_a_draft() -> None:
    body = RecipeIn.model_validate(
        {
            "name": "Tarta",
            "servings": 1.5,
            "ingredients": [
                {"food_id": 1, "amount": 200},
                {"food_id": 2, "amount": 3, "unit": "portion", "portion_id": 9},
            ],
        }
    )

    assert body.draft() == RecipeDraft(
        "Tarta",
        1.5,
        "",
        [IngredientDraft(1, 200), IngredientDraft(2, 3, Unit.PORTION, 9)],
    )
