import pytest

from apps.catalog.domain.quantity import Unit
from apps.catalog.domain.recipe import IngredientDraft, RecipeDraft, recipe_errors

PAPA = IngredientDraft(food_id=1, amount=500)


def test_a_valid_draft_has_no_errors() -> None:
    draft = RecipeDraft(
        "Tarta", 1.5, "Al horno", [PAPA, IngredientDraft(2, 2, Unit.PORTION, 9)]
    )

    assert recipe_errors(draft) == []


@pytest.mark.parametrize(
    ("name", "error"),
    [
        (" ", "Name is required"),
        ("a" * 201, "Name can't be longer than 200 characters"),
    ],
)
def test_rejects_bad_names(name: str, error: str) -> None:
    assert recipe_errors(RecipeDraft(name, 1)) == [error]


@pytest.mark.parametrize(
    ("servings", "error"),
    [
        (0, "Servings must be more than 0"),
        (-1, "Servings must be more than 0"),
        (float("inf"), "Servings must be a finite number"),
        (float("nan"), "Servings must be a finite number"),
    ],
)
def test_rejects_bad_servings(servings: float, error: str) -> None:
    assert recipe_errors(RecipeDraft("Tarta", servings)) == [error]


@pytest.mark.parametrize(
    ("ingredient", "error"),
    [
        (IngredientDraft(1, 0), "Amount must be more than 0"),
        (IngredientDraft(1, float("nan")), "Amount must be a finite number"),
        (
            IngredientDraft(1, 2, Unit.PORTION),
            "Portion is required for the portion unit",
        ),
        (
            IngredientDraft(1, 2, Unit.G, 9),
            "Portion is only allowed with the portion unit",
        ),
    ],
)
def test_rejects_bad_ingredients(ingredient: IngredientDraft, error: str) -> None:
    assert recipe_errors(RecipeDraft("Tarta", 1, ingredients=[ingredient])) == [error]


def test_an_error_shared_by_ingredients_is_reported_once() -> None:
    zero = IngredientDraft(1, 0)

    assert recipe_errors(RecipeDraft("", 0, ingredients=[zero, zero])) == [
        "Name is required",
        "Servings must be more than 0",
        "Amount must be more than 0",
    ]
