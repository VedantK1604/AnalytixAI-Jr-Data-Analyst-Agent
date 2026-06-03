"""Chat endpoints."""

from fastapi import APIRouter, Depends
from analytixai.schemas.base import BaseResponse
from analytixai.schemas.chat import ChatRequest, ChatResponse
from analytixai.schemas.user import CurrentUser
from analytixai.api.dependencies import get_current_user
from analytixai.services.llm_service import llm_service
from analytixai.core.logging import logger

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=BaseResponse)
async def chat(
    request: ChatRequest,
    current_user: CurrentUser = Depends(get_current_user)
):
    """Basic chat endpoint using LLM."""
    
    logger.info("Chat request received", extra={
        "user_id": current_user.user_id,
        "message_length": len(request.message),
        "conversation_id": request.conversation_id
    })

    try:
        # Simple system prompt for now
        system_prompt = (
            "You are AnalytixAI, an expert junior data analyst. "
            "Be helpful, concise, and professional."
            "Must answer in under 50 words."
        )

        response_text = await llm_service.chat_completion(
            user_message=request.message,
            system_prompt=system_prompt,
            current_user=current_user
        )

        return BaseResponse(
            message="Chat response generated successfully",
            data=ChatResponse(
                message=response_text,
                conversation_id=request.conversation_id,
                metadata={
                    "model": llm_service.llm.model_name,
                    "user_id": current_user.user_id
                }
            )
        )

    except Exception as e:
        logger.error("Chat request failed", exc_info=True, extra={"user_id": current_user.user_id})
        return BaseResponse(
            success=False,
            message=f"Failed to generate response: {str(e)}"
        )
