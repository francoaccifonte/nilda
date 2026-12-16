from ninja import Router

from apps.accounts.http import router as http_router
from apps.accounts.views.invites import router as invites_router

router = Router()
router.add_router("", http_router)
router.add_router("", invites_router)
