from django.views.decorators.csrf import csrf_protect
from ninja.decorators import decorate_view

# Ninja exempts its views from CSRF and only checks it for authenticated operations.
csrf_checked = decorate_view(csrf_protect)
