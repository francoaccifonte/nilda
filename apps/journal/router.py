from ninja import Router

from apps.journal.views.log import router as log_router

router = Router()
router.add_router("", log_router)
