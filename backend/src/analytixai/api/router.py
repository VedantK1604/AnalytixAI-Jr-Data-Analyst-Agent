"""Main API router."""

from fastapi import APIRouter
from analytixai.api.endpoints.health import router as health_router

api_router = APIRouter(prefix="/api/v1")

# Include all routers
api_router.include_router(health_router, tags=["Health"])
