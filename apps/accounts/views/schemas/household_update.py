from typing import Annotated

from ninja import Schema
from pydantic import AfterValidator, StringConstraints

from apps.accounts.views.schemas.users import no_nul

HouseholdName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    AfterValidator(no_nul),
]


class HouseholdUpdate(Schema):
    """A field left out stays as it is."""

    name: HouseholdName | None = None
    time_zone: str | None = None
