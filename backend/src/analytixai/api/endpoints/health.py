"""Health check endpoints."""

from fastapi import APIRouter, Depends
from analytixai.core.config import settings
from analytixai.core.logging import logger
from analytixai.schemas.base import BaseResponse
from analytixai.schemas.user import CurrentUser
from analytixai.api.dependencies import get_current_user
from analytixai.services.llm_service import llm_service

router = APIRouter()


@router.get("/health", response_model=BaseResponse)
async def health_check(current_user: CurrentUser = Depends(get_current_user)):
    """Health check endpoint with LLM status."""
    logger.info("Health check called", extra={
        "environment": settings.ENVIRONMENT,
        "user_id": current_user.user_id
    })
    
    return BaseResponse(
        message="Service is healthy",
        data={
            "service": "analytixai-backend",
            "environment": settings.ENVIRONMENT,
            "version": settings.VERSION,
            "user_id": current_user.user_id,
            "llm_model": settings.OPENAI_MODEL,
            "status": "ready"
        }
    )


@router.get("/health/llm", response_model=BaseResponse)
async def llm_health_check(current_user: CurrentUser = Depends(get_current_user)):
    """Test LLM connectivity."""
    try:
        response = await llm_service.chat_completion(
            user_message="Say 'LLM connection successful' in one short sentence.",
            current_user=current_user
        )
        
        return BaseResponse(
            message="LLM health check passed",
            data={
                "llm_model": settings.OPENAI_MODEL,
                "test_response": response
            }
        )
    except Exception as e:
        return BaseResponse(
            success=False,
            message=f"LLM health check failed: {str(e)}"
        )
