from fastapi import APIRouter

from auth.routes import router as auth_router
from scanner.routes import router as scanner_router

router = APIRouter()

router.include_router(auth_router)
router.include_router(scanner_router)

