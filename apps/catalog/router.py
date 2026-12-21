from ninja import Router

from apps.catalog.views.foods import router as foods_router

router = Router()
router.add_router("", foods_router)
