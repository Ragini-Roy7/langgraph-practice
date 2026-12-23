

from typing import Literal
from pydantic import BaseModel, Field, field_validator


class TriageResult(BaseModel):
    category: Literal[
        "bug",
        "feature_request",
        "documentation",
        "question",
        "other"
    ]

    priority: Literal[
        "critical",
        "high",
        "medium",
        "low"
    ]

    summary: str = Field(
        description="A concise summary of the issue."
    )

    reasoning: str = Field(
        description="Explain why this classification was selected."
    )

    suggested_labels: list[str]

    missing_information: list[str]

    confidence: float = Field(
        ge=0,
        le=1,
        description="Model-estimated confidence, not a calibrated probability."
    )

    @field_validator("missing_information", mode="before")
    @classmethod
    def text_to_list(cls, value):
        if isinstance(value, str):
            return [value] if value.strip() else []
        return value
