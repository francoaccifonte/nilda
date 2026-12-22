from apps.accounts.public.dtos import HouseholdDTO, MembershipDTO
from apps.accounts.views.schemas.memberships import MembershipOut


def test_a_membership_is_shown_as_its_household_with_the_role() -> None:
    membership = MembershipDTO(HouseholdDTO(7, "Home", "UTC"), "owner")

    shown = MembershipOut.from_orm(membership).model_dump()

    assert shown == {"id": 7, "name": "Home", "role": "owner", "time_zone": "UTC"}
