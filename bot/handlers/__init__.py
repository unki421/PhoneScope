from aiogram import Router

from .start import router as start_router
from .lookup import router as lookup_router
from .username import router as username_router
from .help import router as help_router

router = Router()
router.include_router(start_router)
router.include_router(lookup_router)
router.include_router(username_router)
router.include_router(help_router)
