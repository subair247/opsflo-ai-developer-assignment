from typing import Literal
from pydantic import BaseModel, Field, field_validator

IssueCategory = Literal["Electrical", "Mechanical", "Sensor", "Unknown"]
PriorityLevel = Literal["Low", "Medium", "High"]

class ComplaintClassification(BaseModel):
    """Schema used to validate classification and priority output from the LLM."""

    category: IssueCategory = Field(
        description="Must be one of: Electrical, Mechanical, Sensor, Unknown"
    )
    priority: PriorityLevel = Field(
        description="Must be one of: Low, Medium, High"
    )

class MaintenanceComplaintRecord(BaseModel):
    """Final structured JSON record returned to the user and stored in SQLite."""

    complaint: str = Field(
        description="Original natural language maintenance complaint"
    )
    category: IssueCategory = Field(
        description="Classified issue category"
    )
    priority: PriorityLevel = Field(
        description="Assigned priority level"
    )

    @field_validator("complaint")
    @classmethod
    def validate_complaint_not_empty(cls, value: str) -> str:
        """Reject empty or whitespace-only complaints."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Complaint text cannot be empty.")
        return cleaned