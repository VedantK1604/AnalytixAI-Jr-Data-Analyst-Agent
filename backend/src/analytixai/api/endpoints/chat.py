"""Chat endpoints."""

from fastapi import APIRouter, Depends
from analytixai.schemas.base import BaseResponse
from analytixai.schemas.chat import ChatRequest, ChatResponse
from analytixai.schemas.user import CurrentUser
from analytixai.api.dependencies import get_current_user
from analytixai.services.memory_service import memory_service
from analytixai.services.data_chat_service import data_chat_service
from analytixai.core.logging import logger
import uuid

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=BaseResponse)
async def chat(
    request: ChatRequest,
    current_user: CurrentUser = Depends(get_current_user)
):
    """Chat endpoint with conversation memory and optional data context."""
    
    conv_id = request.conversation_id or str(uuid.uuid4())
    
    logger.info("Chat request received", extra={
        "user_id": current_user.user_id,
        "conversation_id": conv_id,
        "data_id": request.data_id,
        "message_length": len(request.message)
    })

    try:
        # Store user message
        memory_service.add_message(conv_id, "user", request.message)

        # Generate response with data awareness
        result = await data_chat_service.generate_response(
            message=request.message,
            conversation_id=conv_id,
            data_id=request.data_id,
            current_user=current_user
        )

        response_text = result["text"]
        visualizations = result.get("visualizations", [])

        # Store assistant response (only text)
        memory_service.add_message(conv_id, "assistant", response_text)

        return BaseResponse(
            message="Chat response generated successfully",
            data=ChatResponse(
                message=response_text,
                conversation_id=conv_id,
                data_id=request.data_id,
                metadata={
                    "model": "gpt-4o-mini",
                    "user_id": current_user.user_id,
                    "visualizations_count": len(visualizations)
                }
            )
        )

    except Exception as e:
        logger.error("Chat request failed", exc_info=True, extra={"user_id": current_user.user_id})
        return BaseResponse(
            success=False,
            message=f"Failed to generate response: {str(e)}"
        )
