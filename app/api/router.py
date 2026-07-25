from fastapi import APIRouter
from app.api.v1.sources import router as sources_router
from app.api.v1.research import router as research_router
from app.api.v1.admin import router as admin_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(sources_router)
api_router.include_router(research_router)
api_router.include_router(admin_router)
