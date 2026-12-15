from apps.accounts.views.schemas.user import Credentials, Language


class InviteSignUp(Credentials):
    language: Language = "en"
