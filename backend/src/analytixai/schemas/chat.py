"""Chat-related schemas."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime


class ChatMessage(BaseModel):
    """Single chat message."""
    role: str = "user"  # user or assistant
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    """Request for chat completion."""
    message: str
    conversation_id: Optional[str] = None  # Future use


class ChatResponse(BaseModel):
    """Chat response."""
    message: str
    conversation_id: Optional[str] = None
    metadata: Dict = Field(default_factory=dict)
