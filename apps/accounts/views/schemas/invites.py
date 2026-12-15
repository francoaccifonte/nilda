from apps.accounts.views.schemas.users import Credentials, Language


class InviteSignUp(Credentials):
    language: Language = "en"
