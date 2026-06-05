"""Chat-related schemas."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ChatMessage(BaseModel):
    role: str = "user"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    data_id: Optional[str] = None


class VisualizationOutput(BaseModel):
    type: str
    title: str
    figure_json: Dict[str, Any]


class ChatResponse(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    data_id: Optional[str] = None
    visualizations: List[VisualizationOutput] = Field(default_factory=list)
    metadata: Dict = Field(default_factory=dict)
