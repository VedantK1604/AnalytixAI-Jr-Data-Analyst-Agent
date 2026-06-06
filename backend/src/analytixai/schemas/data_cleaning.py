"""Data Cleaning related schemas."""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional


class CleaningReport(BaseModel):
    """Report of cleaning operations performed."""
    original_rows: int
    original_columns: int
    cleaned_rows: int
    missing_values_filled: int
    duplicates_removed: int
    operations: List[str]
    summary: str


class DataCleaningRequest(BaseModel):
    """Request to clean a dataset."""
    data_id: str
    auto_clean: bool = True
    custom_instructions: Optional[str] = None
