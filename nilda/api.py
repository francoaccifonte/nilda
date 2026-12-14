from ninja import NinjaAPI

from apps.accounts.http import router as accounts_router

# Swagger UI needs Django templates, which this project doesn't configure.
api = NinjaAPI(docs_url=None)
api.add_router("", accounts_router)
