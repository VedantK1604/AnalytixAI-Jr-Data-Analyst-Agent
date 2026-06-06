"""Visualization Agent for LangGraph - Robust version."""

from typing import Any
from analytixai.agents.state import AgentState
from analytixai.services.visualization_service import visualization_service
from analytixai.core.logging import logger
from analytixai.schemas.user import CurrentUser


async def visualization_node(state: AgentState) -> AgentState:
    """Generate visualizations based on current data and query."""
    
    data_id = state.get("data_id")
    if not data_id:
        if "final_response" not in state or state["final_response"] is None:
            state["final_response"] = {}
        state["final_response"]["visualizations"] = []
        return state

    user_query = state["messages"][-1]["content"]

    # Create mock user for compatibility
    mock_user = CurrentUser(
        user_id=state.get("user_id", "local-user-001"),
        email="agent@analytixai.local",
        tenant_id=state.get("tenant_id", "default")
    )

    try:
        visualizations = await visualization_service.generate_visualizations(
            data_id=data_id,
            user_query=user_query,
            current_user=mock_user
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
