from ninja import Router

from apps.catalog.views.foods import router as foods_router
from apps.catalog.views.recipes import router as recipes_router

router = Router()
router.add_router("", foods_router)
router.add_router("", recipes_router)
