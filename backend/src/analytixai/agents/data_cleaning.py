"""Data Cleaning Agent Node for LangGraph."""

from analytixai.agents.state import AgentState
from analytixai.services.data_cleaning.service import data_cleaning_service
from analytixai.schemas.user import CurrentUser
from analytixai.core.logging import logger


async def data_cleaning_node(state: AgentState) -> AgentState:
    """Apply data cleaning when supervisor decides it's needed."""
    
    data_id = state.get("data_id")
    if not data_id:
        state["final_response"] = {"message": "No data to clean."}
        return state

    # Create mock user for agent context
    mock_user = CurrentUser(
        user_id=state.get("user_id", "local-user-001"),
        email="agent@analytixai.local",
        tenant_id=state.get("tenant_id", "default")
    )

    try:
        _, report = await data_cleaning_service.clean_data(
            data_id=data_id,
            current_user=mock_user,
            auto_clean=True
        )

        if "final_response" not in state or state["final_response"] is None:
            state["final_response"] = {}

        state["final_response"]["cleaning_report"] = report.model_dump()
        state["final_response"]["message"] = f"✅ Data cleaned successfully. {report.summary}"

        logger.info("Data cleaning node executed", extra={
            "user_id": state.get("user_id"),
            "data_id": data_id,
            "operations": len(report.operations)
        })

    except Exception as e:
        logger.error("Cleaning node failed", exc_info=True)
        state["final_response"] = {"message": f"Cleaning failed: {str(e)}"}

    return state
