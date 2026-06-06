"""Schemas for agent structured outputs."""

from pydantic import BaseModel, Field
from typing import Literal, Optional


class SupervisorDecision(BaseModel):
    """Structured decision from Supervisor Agent."""
    
    next_action: Literal[
        "data_retrieval", 
        "cleaning", 
        "visualization", 
        "analysis", 
        "report", 
        "final_answer"
    ] = Field(description="The next action the system should take")
    
    output_type: Literal["table_only", "table_graphs", "report", "ppt"] = Field(
        description="Desired output format"
    )
    
    reasoning: str = Field(description="Brief reasoning for the decision")
    confidence: float = Field(description="Confidence score between 0.0 and 1.0", ge=0.0, le=1.0)


class PandasCodeOutput(BaseModel):
    """Structured pandas code output."""
    code: str = Field(description="Single line or short valid pandas code using 'df' variable")
    explanation: str = Field(description="Brief explanation of what the code does")
