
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


def test_rule_based_analysis_detects_food_safety():
    result = analyze_review(
        "I found a piece of plastic in my biryani.",
        model=object(),
    )

    assert result.sentiment == "negative"
    assert result.risk_level == "critical"
    assert result.requires_approval is True


def test_rule_based_analysis_detects_hygiene():
    result = analyze_review(
        "The restaurant had a dirty kitchen.",
        model=object(),
    )

    assert result.risk_level == "high"
    assert result.requires_approval is True


def test_rule_based_analysis_handles_normal_feedback():
    result = analyze_review(
        "The service was good and the food was delicious.",
        model=object(),
    )

    assert result.risk_level == "low"
    assert result.requires_approval is False


def test_structured_model_receives_brand_guidelines():
    class FakeStructuredModel:
        def invoke(self, prompt):
            assert "Use polite and professional English." in prompt

            return {
                "sentiment": "positive",
                "risk_level": "low",
                "requires_approval": False,
                "reason": "Positive customer feedback.",
                "draft_response": "Thank you for visiting us!",
            }

    class FakeModel:
        def with_structured_output(self, schema):
            assert schema is ReviewAnalysis
            return FakeStructuredModel()

    result = analyze_review(
        "The food was excellent.",
        model=FakeModel(),
        guidelines="Use polite and professional English.",
    )

    assert result.sentiment == "positive"
    assert result.risk_level == "low"


def test_model_cannot_downgrade_food_safety_risk():
    class FakeStructuredModel:
        def invoke(self, prompt):
            return {
                "sentiment": "negative",
                "risk_level": "low",
                "requires_approval": False,
                "reason": "Minor complaint.",
                "draft_response": "Thank you for your feedback.",
            }

    class FakeModel:
        def with_structured_output(self, schema):
            return FakeStructuredModel()

    result = analyze_review(
        "I found glass in my food.",
        model=FakeModel(),
    )

    assert result.risk_level == "critical"
    assert result.requires_approval is True
    assert "food-safety" in result.reason.lower()
