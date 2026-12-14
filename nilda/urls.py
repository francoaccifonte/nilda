from django.urls import path, re_path

from nilda.api import api
from nilda.health import healthz
from nilda.spa import spa

urlpatterns = [
    path("healthz", healthz),
    path("api/v1/", api.urls),
    re_path(r"^(?!api/).*$", spa),
]
