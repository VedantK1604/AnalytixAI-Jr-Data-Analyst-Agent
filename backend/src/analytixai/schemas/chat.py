"""Chat-related schemas - Enhanced for rich output."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ChatMessage(BaseModel):
    role: str = "user"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    """Request for chat completion."""
    message: str
    conversation_id: Optional[str] = None
    data_id: Optional[str] = None


class VisualizationOutput(BaseModel):
    type: str
    title: str
    figure_json: Dict[str, Any]


class TablePreview(BaseModel):
    columns: List[str]
    rows: List[Dict[str, Any]]
    total_rows: int


class ChatResponse(BaseModel):
    """Rich response from the agent."""
    message: str
    conversation_id: Optional[str] = None
    data_id: Optional[str] = None
    table_preview: Optional[TablePreview] = None
    visualizations: List[VisualizationOutput] = Field(default_factory=list)
    cleaning_report: Optional[Dict] = None
    metadata: Dict = Field(default_factory=dict)
