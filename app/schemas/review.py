from typing import Literal

from pydantic import BaseModel, Field


class ReviewAnalysis(BaseModel):
    """Structured output for customer review analysis."""

    sentiment: Literal["positive", "neutral", "negative"] = Field(
        description="Overall sentiment of the customer review."
    )

    risk_level: Literal["low", "medium", "high", "critical"] = Field(
        description="Risk level associated with the review."
    )

    requires_approval: bool = Field(
        description="Whether the response requires human approval."
    )

    reason: str = Field(
        description="Short explanation of the sentiment and risk classification."
    )

    draft_response: str = Field(
        description="Personalized response to the customer's review."
    )