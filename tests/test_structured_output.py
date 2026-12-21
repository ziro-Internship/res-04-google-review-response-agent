import pytest
from pydantic import ValidationError

from app.schemas.review import ReviewAnalysis
from app.structured_output import analyze_review


def test_review_analysis_valid_data():
    result = ReviewAnalysis(
        sentiment="negative",
        risk_level="high",
        requires_approval=True,
        reason="Customer reported a hygiene issue.",
        draft_response="We sincerely apologize for your experience.",
    )

    assert result.sentiment == "negative"
    assert result.risk_level == "high"
    assert result.requires_approval is True


def test_review_analysis_rejects_invalid_sentiment():
    with pytest.raises(ValidationError):
        ReviewAnalysis(
            sentiment="very_bad",
            risk_level="high",
            requires_approval=True,
            reason="Invalid sentiment.",
            draft_response="We apologize.",
        )


def test_review_analysis_rejects_invalid_risk():
    with pytest.raises(ValidationError):
        ReviewAnalysis(
            sentiment="negative",
            risk_level="extreme",
            requires_approval=True,
            reason="Invalid risk.",
            draft_response="We apologize.",
        )


def test_analyze_review_rejects_empty_text():
    with pytest.raises(ValueError):
        analyze_review("")