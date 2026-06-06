"""Main API router."""

from fastapi import APIRouter
from analytixai.api.endpoints.health import router as health_router
from analytixai.api.endpoints.chat import router as chat_router
from analytixai.api.endpoints.data import router as data_router
from analytixai.api.endpoints.cleaning import router as cleaning_router
from analytixai.api.endpoints.report import router as report_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(health_router, tags=["Health"])
api_router.include_router(chat_router, tags=["Chat"])
api_router.include_router(data_router, tags=["Data"])
api_router.include_router(cleaning_router, tags=["Cleaning"])
api_router.include_router(report_router, tags=["Report"])
