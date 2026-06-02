"""Health check endpoints."""

from fastapi import APIRouter, Depends
from analytixai.core.config import settings
from analytixai.core.logging import logger
from analytixai.schemas.base import BaseResponse
from analytixai.schemas.user import CurrentUser
from analytixai.api.dependencies import get_current_user

router = APIRouter()


@router.get("/health", response_model=BaseResponse)
async def health_check(current_user: CurrentUser = Depends(get_current_user)):
    """Health check endpoint with user context."""
    logger.info("Health check called", extra={
        "environment": settings.ENVIRONMENT,
        "user_id": current_user.user_id
    })
    
    return BaseResponse(
        message="Service is healthy",
        data={
            "service": "analytixai-backend",
            "environment": settings.ENVIRONMENT,
            "version": "0.1.0",
            "user_id": current_user.user_id
        }
    )
