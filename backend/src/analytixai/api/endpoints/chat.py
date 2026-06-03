"""Chat endpoints."""

from fastapi import APIRouter, Depends
from analytixai.schemas.base import BaseResponse
from analytixai.schemas.chat import ChatRequest, ChatResponse
from analytixai.schemas.user import CurrentUser
from analytixai.api.dependencies import get_current_user
from analytixai.services.llm_service import llm_service
from analytixai.services.memory_service import memory_service
from analytixai.core.logging import logger
from analytixai.core.config import settings
import uuid

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=BaseResponse)
async def chat(
    request: ChatRequest,
    current_user: CurrentUser = Depends(get_current_user)
):
    """Chat endpoint with conversation memory."""
    
    conv_id = request.conversation_id or str(uuid.uuid4())
    
    logger.info("Chat request received", extra={
        "user_id": current_user.user_id,
        "conversation_id": conv_id,
        "message_length": len(request.message)
    })

    try:
        # Add user message to memory
        memory_service.add_message(conv_id, "user", request.message)

        # Get full history
        history = memory_service.get_history_for_llm(conv_id)

        # System prompt
        system_prompt = (
            "You are AnalytixAI, an expert junior data analyst. "
            "Be helpful, concise, professional, and data-focused."
        )

        # Call LLM with full history
        response_text = await llm_service.chat_completion(
            user_message=request.message,
            system_prompt=system_prompt,
            history=history[:-1],  # Exclude the latest user message (already added)
            current_user=current_user
        )

        # Store assistant response
        memory_service.add_message(conv_id, "assistant", response_text)

        return BaseResponse(
            message="Chat response generated successfully",
            data=ChatResponse(
                message=response_text,
                conversation_id=conv_id,
                metadata={
                    "model": settings.OPENAI_MODEL,
                    "user_id": current_user.user_id,
                    "history_length": len(history)
                }
            )
        )

    except Exception as e:
        logger.error("Chat request failed", exc_info=True, extra={"user_id": current_user.user_id})
        return BaseResponse(
            success=False,
            message=f"Failed to generate response: {str(e)}"
        )
