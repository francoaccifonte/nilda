from ninja import Router

from apps.planning.views.leftovers import router as leftovers_router
from apps.planning.views.planned_meals import router as planned_meals_router

router = Router()
router.add_router("", planned_meals_router)
router.add_router("", leftovers_router)
