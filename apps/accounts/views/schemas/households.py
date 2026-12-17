from ninja import Schema


class HouseholdOut(Schema):
    id: int
    name: str


class MemberOut(Schema):
    user_id: int
    email: str
    role: str


class HouseholdDetail(HouseholdOut):
    time_zone: str
    members: list[MemberOut]
