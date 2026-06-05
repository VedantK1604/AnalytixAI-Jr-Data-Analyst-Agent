"""Base schemas for consistent API responses."""

from pydantic import BaseModel, Field
from typing import Any, Optional, Dict
from datetime import datetime


class BaseResponse(BaseModel):
    """Base response model for all API endpoints."""
    success: bool = True
    message: str = "Operation successful"
    data: Optional[Any] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ErrorDetail(BaseModel):
    """Error detail model."""
    code: str
    message: str
    details: Optional[Dict] = None


class ErrorResponse(BaseModel):
    """Standardized error response."""
    success: bool = False
    error: ErrorDetail
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
