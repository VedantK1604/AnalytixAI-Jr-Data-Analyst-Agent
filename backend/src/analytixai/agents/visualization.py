"""Visualization Agent for LangGraph - Robust version."""

from typing import Any
from analytixai.agents.state import AgentState
from analytixai.services.visualization_service import visualization_service
from analytixai.core.logging import logger


async def visualization_node(state: AgentState) -> AgentState:
    """Generate visualizations based on current data and query."""
    
    data_id = state.get("data_id")
    if not data_id:
        if "final_response" not in state or state["final_response"] is None:
            state["final_response"] = {}
        state["final_response"]["visualizations"] = []
        return state

    user_query = state["messages"][-1]["content"]

    try:
        visualizations = await visualization_service.generate_visualizations(
            data_id=data_id,
            user_query=user_query,
            current_user=None
        )

        # Ensure final_response exists
        if "final_response" not in state or state["final_response"] is None:
            state["final_response"] = {}

        state["final_response"]["visualizations"] = visualizations

        logger.info("Visualization node executed", extra={
            "user_id": state.get("user_id"),
            "data_id": data_id,
            "chart_count": len(visualizations)
        })

    except Exception as e:
        logger.error("Visualization node failed", exc_info=True)
        if "final_response" not in state or state["final_response"] is None:
            state["final_response"] = {}
        state["final_response"]["visualizations"] = []

    return state
