from typing import Annotated, Any, Literal

from ninja import Schema
from pydantic import AfterValidator, StringConstraints

from apps.accounts import services
from apps.accounts.models import User
from apps.accounts.public.dtos import MembershipDTO
from apps.accounts.public.households import memberships_of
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

    @staticmethod
    def resolve_household(user: User, context: dict[str, Any]) -> MembershipDTO | None:
        return services.active_membership(user.id, context["request"].session)

    @staticmethod
    def resolve_households(user: User) -> list[MembershipDTO]:
        return memberships_of(user.id)


class Credentials(Schema):
    email: Annotated[str, StringConstraints(max_length=254), AfterValidator(no_nul)]
    password: str


class MeUpdate(Schema):
    language: Language
