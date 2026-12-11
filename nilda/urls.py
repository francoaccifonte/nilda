from django.urls import path

from nilda.health import healthz

urlpatterns = [
    path("healthz", healthz),
]
