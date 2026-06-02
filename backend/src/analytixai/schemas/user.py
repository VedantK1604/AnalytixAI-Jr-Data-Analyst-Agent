"""User-related schemas."""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class CurrentUser(BaseModel):
    """Current authenticated user context."""
    user_id: str = Field(..., alias="sub")
    email: Optional[str] = None
    tenant_id: Optional[str] = "default"
    roles: List[str] = Field(default_factory=lambda: ["user"])
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

    class Config:
        populate_by_name = True
