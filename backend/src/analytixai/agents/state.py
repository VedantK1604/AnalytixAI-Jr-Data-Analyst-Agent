"""LangGraph state definition."""

from typing import TypedDict, List, Optional, Dict, Any
from pydantic import BaseModel


class AgentState(TypedDict):
    """Shared state for the LangGraph workflow."""
    messages: List[Dict[str, str]]
    user_id: str
    tenant_id: str
    data_id: Optional[str]
    conversation_id: str
    next_action: Optional[str]  # "data_retrieval", "visualization", "final_answer", etc.
    output_type: str  # "table_only", "table_graphs", "report"
    final_response: Optional[Dict[str, Any]]
