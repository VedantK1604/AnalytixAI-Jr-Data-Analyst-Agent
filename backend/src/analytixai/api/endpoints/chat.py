"""Chat endpoints - Now using LangGraph."""

from fastapi import APIRouter, Depends
from analytixai.schemas.base import BaseResponse
from analytixai.schemas.chat import ChatRequest, ChatResponse, VisualizationOutput
from analytixai.schemas.user import CurrentUser
from analytixai.api.dependencies import get_current_user
from analytixai.services.memory_service import memory_service
from analytixai.agents.supervisor import graph
from analytixai.core.logging import logger
import uuid

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=BaseResponse)
async def chat(
    request: ChatRequest,
    current_user: CurrentUser = Depends(get_current_user)
):
    """Chat endpoint powered by LangGraph Supervisor."""
    
    conv_id = request.conversation_id or str(uuid.uuid4())
    
    logger.info("LangGraph chat request received", extra={
        "user_id": current_user.user_id,
        "conversation_id": conv_id,
        "data_id": request.data_id
    })

    try:
        memory_service.add_message(conv_id, "user", request.message)

        # Prepare initial state
        initial_state = {
            "messages": [{"role": "user", "content": request.message}],
            "user_id": current_user.user_id,
            "tenant_id": current_user.tenant_id,
            "data_id": request.data_id,
            "conversation_id": conv_id,
            "next_action": None,
            "output_type": "table_graphs",
            "final_response": None
        }

        # Run the graph
        result = await graph.ainvoke(initial_state)

        response_text = result.get("final_response", {}).get("message", "I processed your request.")

        memory_service.add_message(conv_id, "assistant", response_text)

        return BaseResponse(
            message="Response generated via LangGraph",
            data=ChatResponse(
                message=response_text,
                conversation_id=conv_id,
                data_id=request.data_id,
                visualizations=[],
                metadata={"model": "gpt-4o-mini"}
            )
        )

    except Exception as e:
        logger.error("LangGraph request failed", exc_info=True)
        return BaseResponse(success=False, message=str(e))
