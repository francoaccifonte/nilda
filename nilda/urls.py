from django.urls import path, re_path

from nilda.health import healthz
from nilda.spa import spa

urlpatterns = [
    path("healthz", healthz),
    re_path(r"^(?!api/).*$", spa),
]
