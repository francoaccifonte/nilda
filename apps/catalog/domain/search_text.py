import unicodedata


def search_text(text: str) -> str:
    """`text` as search compares it: lowercase, without accents."""
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return "".join(char for char in decomposed if not unicodedata.combining(char))
