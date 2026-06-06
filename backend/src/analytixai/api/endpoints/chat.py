"""Chat endpoints - LangGraph powered."""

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

        # Run the full graph
        result = await graph.ainvoke(initial_state)

        final_resp = result.get("final_response", {})
        response_text = final_resp.get("message", "I processed your request.")
        visualizations = final_resp.get("visualizations", [])

        memory_service.add_message(conv_id, "assistant", response_text)

        # Convert visualizations to Pydantic models
        viz_outputs = []
        for viz in visualizations:
            try:
                viz_outputs.append(VisualizationOutput(**viz))
            except Exception:
                pass

        return BaseResponse(
            message="Response generated via LangGraph",
            data=ChatResponse(
                message=response_text,
                conversation_id=conv_id,
                data_id=request.data_id,
                visualizations=viz_outputs,
                metadata={
                    "model": "gpt-4o-mini",
                    "has_cleaning": "cleaning_report" in final_resp
                }
            )
        )

    except Exception as e:
        logger.error("LangGraph request failed", exc_info=True)
        return BaseResponse(success=False, message=str(e))
