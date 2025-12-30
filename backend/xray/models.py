"""
Data models for X-Ray traces and steps
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
import uuid


class XRayStep(BaseModel):
    """Represents a single step in a multi-step process"""

    step_name: str = Field(..., description="Name/identifier for this step")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    input_data: Dict[str, Any] = Field(default_factory=dict, description="Input to this step")
    output_data: Dict[str, Any] = Field(default_factory=dict, description="Output from this step")
    reasoning: str = Field(default="", description="Why this decision was made")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional context (filters, evaluations, etc.)")
    duration_ms: Optional[float] = Field(None, description="Step execution time in milliseconds")

    class Config:
        json_schema_extra = {
            "example": {
                "step_name": "apply_filters",
                "input_data": {"candidates_count": 50},
                "output_data": {"passed": 12, "failed": 38},
                "reasoning": "Applied price, rating, and review count filters",
                "metadata": {"filters_applied": {"min_rating": 3.8}}
            }
        }


class XRayTrace(BaseModel):
    """Represents a complete execution trace with all steps"""

    trace_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = Field(..., description="Name/description of this execution")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    steps: List[XRayStep] = Field(default_factory=list)
    status: str = Field(default="running", description="running, completed, failed")
    error: Optional[str] = Field(None, description="Error message if execution failed")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Trace-level metadata")

    class Config:
        json_schema_extra = {
            "example": {
                "trace_id": "123e4567-e89b-12d3-a456-426614174000",
                "name": "Competitor Selection",
                "status": "completed",
                "steps": []
            }
        }
