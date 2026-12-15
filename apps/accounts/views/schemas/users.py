from typing import Annotated, Literal

from ninja import Schema
from pydantic import AfterValidator, StringConstraints

from apps.accounts.views.schemas.memberships import MembershipOut

Language = Literal["en", "es-AR"]


def no_nul(value: str) -> str:
    # Postgres text cannot hold NUL.
    if "\x00" in value:
        raise ValueError("must not contain NUL characters")
    return value


class Me(Schema):
    email: str
    language: str
    household: MembershipOut | None
    households: list[MembershipOut]


class Credentials(Schema):
    email: Annotated[str, StringConstraints(max_length=254), AfterValidator(no_nul)]
    password: str
