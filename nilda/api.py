from django.http import HttpRequest, HttpResponse
from ninja import NinjaAPI
from ninja.errors import ValidationError

from apps.accounts.router import router as accounts_router
from apps.catalog.router import router as catalog_router
from apps.journal.router import router as journal_router
from apps.planning.router import router as planning_router

# Swagger UI needs Django templates, which this project doesn't configure.
api = NinjaAPI(docs_url=None)
api.add_router("", accounts_router)
api.add_router("", catalog_router)
api.add_router("", journal_router)
api.add_router("", planning_router)


@api.exception_handler(ValidationError)
def invalid_input(request: HttpRequest, error: ValidationError) -> HttpResponse:
    detail = " ".join(f"{e['loc'][-1]}: {e['msg']}" for e in error.errors)
    return api.create_response(request, {"detail": detail}, status=422)
