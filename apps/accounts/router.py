from ninja import Router

from apps.accounts.views.auth import router as auth_router
from apps.accounts.views.households import router as households_router
from apps.accounts.views.invites import router as invites_router
from apps.accounts.views.me import router as me_router
from apps.accounts.views.plan_defaults import router as plan_defaults_router
from apps.accounts.views.time_zones import router as time_zones_router

router = Router()
router.add_router("", auth_router)
router.add_router("", me_router)
router.add_router("", households_router)
router.add_router("", plan_defaults_router)
router.add_router("", invites_router)
router.add_router("", time_zones_router)
