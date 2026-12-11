import os
from pathlib import Path

import dj_database_url

from nilda import logging as nilda_logging

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ["SECRET_KEY"]
DEBUG = os.environ.get("DEBUG", "false").lower() == "true"
ALLOWED_HOSTS = [h for h in os.environ.get("ALLOWED_HOSTS", "").split(",") if h]
TIME_ZONE = os.environ.get("TIME_ZONE", "America/Argentina/Buenos_Aires")
GIT_SHA = os.environ.get("GIT_SHA", "unknown")
DATABASES = {"default": dj_database_url.parse(os.environ["DATABASE_URL"])}

INSTALLED_APPS = ["django.contrib.staticfiles", "apps.accounts"]
MIDDLEWARE = [
    "nilda.middleware.RequestIdMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
]

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "web" / "dist"]
WHITENOISE_USE_FINDERS = True
SPA_INDEX = BASE_DIR / "web" / "dist" / "index.html"

LOGGING = nilda_logging.LOGGING
nilda_logging.configure()

ROOT_URLCONF = "nilda.urls"
WSGI_APPLICATION = "nilda.wsgi.application"
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
