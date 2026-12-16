from typing import Annotated

from pydantic import AfterValidator, StringConstraints

from apps.accounts.views.schemas.invites import InviteSignUp
from apps.accounts.views.schemas.users import no_nul


class SignUp(InviteSignUp):
    household_name: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
        AfterValidator(no_nul),
    ]
