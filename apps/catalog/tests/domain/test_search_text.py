import pytest

from apps.catalog.domain.search_text import search_text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Puré de tomate", "pure de tomate"),
        ("PECHUGA", "pechuga"),
        ("Ñoquis", "noquis"),
        ("Ananá", "anana"),
        ("", ""),
    ],
)
def test_drops_case_and_accents(text: str, expected: str) -> None:
    assert search_text(text) == expected
