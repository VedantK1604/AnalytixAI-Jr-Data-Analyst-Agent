"""Chat endpoints - LangGraph powered with polished response."""

from fastapi import APIRouter, Depends
from analytixai.schemas.base import BaseResponse
from analytixai.schemas.chat import ChatRequest, ChatResponse, VisualizationOutput, TablePreview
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
    """Chat endpoint powered by LangGraph - Rich polished response."""
    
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

        result = await graph.ainvoke(initial_state)

        final_resp = result.get("final_response", {})
        response_text = final_resp.get("message", "I processed your request.")
        visualizations = final_resp.get("visualizations", [])
        cleaning_report = final_resp.get("cleaning_report")

        memory_service.add_message(conv_id, "assistant", response_text)

        # Convert visualizations
        viz_outputs = [VisualizationOutput(**viz) for viz in visualizations if isinstance(viz, dict)]

        # Add table preview if data exists
        table_preview = None
        if request.data_id:
            # Simple preview - can be enhanced later
            table_preview = TablePreview(
                columns=["Preview available in full analysis"],
                rows=[],
                total_rows=0
            )

        return BaseResponse(
            message="Response generated via LangGraph",
            data=ChatResponse(
                message=response_text,
                conversation_id=conv_id,
                data_id=request.data_id,
                table_preview=table_preview,
                visualizations=viz_outputs,
                cleaning_report=cleaning_report,
                metadata={
                    "model": "gpt-4o-mini",
                    "has_cleaning": cleaning_report is not None,
                    "visualizations_count": len(viz_outputs)
                }
            )
        )

    except Exception as e:
        logger.error("LangGraph request failed", exc_info=True)
        return BaseResponse(success=False, message=str(e))
