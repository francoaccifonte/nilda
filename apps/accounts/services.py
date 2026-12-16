from collections.abc import Mapping
from typing import Any

from apps.accounts.public.dtos import MembershipDTO
from apps.accounts.public.households import memberships_of

# Session key of the active household.
SESSION_HOUSEHOLD = "household_id"


def active_membership(user_id: int, session: Mapping[str, Any]) -> MembershipDTO | None:
    """The household picked in the session, else the user's only one."""
    memberships = memberships_of(user_id)
    selected = session.get(SESSION_HOUSEHOLD)
    for membership in memberships:
        if membership.household.id == selected:
            return membership
    return memberships[0] if len(memberships) == 1 else None
