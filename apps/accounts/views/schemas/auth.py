from apps.accounts.views.schemas.household_update import HouseholdName
from apps.accounts.views.schemas.invites import InviteSignUp


class SignUp(InviteSignUp):
    household_name: HouseholdName
