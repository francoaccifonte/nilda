from datetime import datetime

from ninja import Schema

from apps.accounts.views.schemas.users import Credentials, Language


class InviteSignUp(Credentials):
    language: Language = "en"


class InviteCreated(Schema):
    token: str
    expires_at: datetime


class InviteOut(Schema):
    household_name: str
    expires_at: datetime
