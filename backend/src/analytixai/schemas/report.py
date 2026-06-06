"""Report and PPT generation schemas."""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class ReportRequest(BaseModel):
    conversation_id: str
    data_id: Optional[str] = None
    include_visualizations: bool = True
    include_cleaning_report: bool = True


class GeneratedReport(BaseModel):
    report_id: str
    pdf_url: Optional[str] = None
    ppt_url: Optional[str] = None
    message: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
