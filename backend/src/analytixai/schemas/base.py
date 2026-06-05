"""Base schemas for consistent API responses with robust JSON serialization."""

from pydantic import BaseModel, Field
from typing import Any, Optional, Dict
from datetime import datetime


def format_datetime(dt: datetime) -> str:
    """Safely format datetime for JSON."""
    return dt.isoformat()


class BaseResponse(BaseModel):
    """Base response model."""
    success: bool = True
    message: str = "Operation successful"
    data: Optional[Any] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {
            datetime: format_datetime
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
            datetime: format_datetime
        }
