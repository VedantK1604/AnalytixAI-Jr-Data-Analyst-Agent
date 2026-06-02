"""Health check endpoints."""

from fastapi import APIRouter
from analytixai.core.config import settings
from analytixai.core.logging import logger
from analytixai.schemas.base import BaseResponse

router = APIRouter()


@router.get("/health", response_model=BaseResponse)
async def health_check():
    """Health check endpoint."""
    logger.info("Health check called", extra={"environment": settings.ENVIRONMENT})
    
    return BaseResponse(
        message="Service is healthy",
        data={
            "service": "analytixai-backend",
            "environment": settings.ENVIRONMENT,
            "version": "0.1.0"
        }
    )
