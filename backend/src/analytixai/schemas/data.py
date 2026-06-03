"""Data ingestion related schemas."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class DataProfile(BaseModel):
    """Basic data profile summary."""
    filename: str
    file_type: str
    num_rows: int
    num_columns: int
    columns: List[str]
    sample_data: List[Dict[str, Any]]
    summary_stats: Optional[Dict] = None
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)


class DataUploadResponse(BaseModel):
    """Response after successful upload."""
    data_id: str
    filename: str
    profile: DataProfile
    message: str = "Data uploaded and profiled successfully"
