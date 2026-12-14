from dataclasses import dataclass


@dataclass(frozen=True)
class HouseholdDTO:
    id: int
    name: str


@dataclass(frozen=True)
class MemberDTO:
    user_id: int
    email: str
    role: str


@dataclass(frozen=True)
class MembershipDTO:
    household: HouseholdDTO
    role: str
