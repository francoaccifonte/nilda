from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.views.decorators.http import require_GET


@require_GET
def spa(request: HttpRequest) -> HttpResponse:
    return HttpResponse(settings.SPA_INDEX.read_bytes(), content_type="text/html")
