
"""Structured output support for restaurant review analysis."""

from app.llm import get_llm
from app.schemas.review import ReviewAnalysis


FOOD_SAFETY_TERMS = (
    "plastic",
    "glass",
    "metal",
    "foreign object",
    "piece of wire",
    "food poisoning",
    "contamination",
    "contaminated",
    "spoiled food",
    "rotten food",
    "insect",
    "cockroach",
    "rat",
    "mouse",
    "mold",
    "mould",
)

HYGIENE_TERMS = (
    "unhygienic",
    "hygiene",
    "dirty kitchen",
    "dirty restaurant",
    "dirty utensils",
    "unclean",
    "hair in food",
    "allergic reaction",
    "allergy reaction",
    "made me sick",
    "fell ill",
)

NEGATIVE_TERMS = (
    "bad",
    "poor",
    "terrible",
    "disappointed",
    "unhappy",
    "worst",
    "dirty",
    "slow",
    "cold",
    "rude",
    "problem",
    "issue",
    "complaint",
    "wrong",
    "sick",
    "plastic",
    "glass",
    "metal",
    "foreign object",
    "piece of wire",
    "food poisoning",
    "contamination",
    "contaminated",
    "spoiled food",
    "rotten food",
    "insect",
    "cockroach",
    "rat",
    "mouse",
    "mold",
    "mould",
    "unhygienic",
    "hygiene",
    "dirty kitchen",
    "dirty restaurant",
    "dirty utensils",
    "unclean",
    "hair in food",
    "allergic reaction",
    "allergy reaction",
    "made me sick",
    "fell ill",
)


def _contains_term(text: str, terms: tuple[str, ...]) -> bool:
    """Check for relevant terms in review text."""
    normalized = text.lower()
    return any(term in normalized for term in terms)


def _rule_based_analysis(review_text: str) -> ReviewAnalysis:
    """Provide a local fallback when the model lacks structured output."""

    safety_issue = _contains_term(review_text, FOOD_SAFETY_TERMS)
    hygiene_issue = _contains_term(review_text, HYGIENE_TERMS)

    is_negative = _contains_term(review_text, NEGATIVE_TERMS)

    if safety_issue:
        risk_level = "critical"
        requires_approval = True
        reason = (
            "The review mentions a potential food-safety issue. "
            "The response requires human review."
        )

    elif hygiene_issue:
        risk_level = "high"
        requires_approval = True
        reason = (
            "The review mentions a hygiene or customer-safety concern. "
            "The response requires human review."
        )

    elif is_negative:
        risk_level = "medium"
        requires_approval = False
        reason = "The review contains negative customer feedback."

    else:
        risk_level = "low"
        requires_approval = False
        reason = "No serious safety concern was identified."

    sentiment = "negative" if is_negative else "neutral"

    if requires_approval:
        draft_response = (
            "Thank you for bringing this serious concern to our attention. "
            "We sincerely apologize for your experience. We take food "
            "safety and hygiene seriously, and your concern needs to be "
            "reviewed by restaurant management before we respond."
        )
    else:
        draft_response = (
            "Thank you for sharing your feedback with us. "
            "We appreciate you taking the time to let us know about "
            "your experience. Your feedback will help us improve."
        )

    return ReviewAnalysis(
        sentiment=sentiment,
        risk_level=risk_level,
        requires_approval=requires_approval,
        reason=reason,
        draft_response=draft_response,
    )


def analyze_review(
    review_text: str,
    model=None,
    config=None,
    guidelines: str = "",
) -> ReviewAnalysis:
    """Analyze a customer review and return validated structured output.

    Args:
        review_text: Customer review or review-analysis request.
        model: Optional injected LangChain model.
        config: Optional RunnableConfig, including Langfuse callbacks.
        guidelines: Retrieved restaurant-specific brand guidelines.
    """

    if not review_text or not review_text.strip():
        raise ValueError("Review text cannot be empty.")

    active_model = model or get_llm()

    # Fallback for OfflineLLM and models without structured output.
    if not hasattr(active_model, "with_structured_output"):
        return _rule_based_analysis(review_text)

    structured_model = active_model.with_structured_output(
        ReviewAnalysis
    )

    prompt = f"""Analyze this restaurant customer review.

Review:
{review_text}

Restaurant brand guidelines:
{guidelines or "No restaurant-specific guidelines were retrieved."}

Return a structured analysis containing:
- sentiment: positive, neutral, or negative
- risk_level: low, medium, high, or critical
- requires_approval: true for serious food safety, hygiene,
  contamination, or customer safety complaints
- reason: a short explanation
- draft_response: a personalized and professional response

Do not invent restaurant facts.
Do not promise compensation or claim that an investigation has
already happened.
For serious safety concerns, make the draft suitable for human review.
"""

    if config:
        analysis = structured_model.invoke(prompt, config=config)
    else:
        analysis = structured_model.invoke(prompt)

    if isinstance(analysis, dict):
        analysis = ReviewAnalysis.model_validate(analysis)

    # Deterministic safety override: the model cannot downgrade
    # an explicitly identified food-safety or hygiene concern.
    safety_issue = _contains_term(review_text, FOOD_SAFETY_TERMS)
    hygiene_issue = _contains_term(review_text, HYGIENE_TERMS)

    if safety_issue or hygiene_issue:
        updated_risk = "critical" if safety_issue else "high"

        updated_reason = (
            "The review mentions a potential food-safety concern. "
            "Human approval is required."
            if safety_issue
            else
            "The review mentions a hygiene or customer-safety concern. "
            "Human approval is required."
        )

        updated_draft = analysis.draft_response

        if not updated_draft.strip():
            updated_draft = (
                "Thank you for bringing this concern to our attention. "
                "We take food safety and hygiene seriously. "
                "Your concern needs to be reviewed by restaurant "
                "management before a response is issued."
            )

        analysis = analysis.model_copy(
            update={
                "sentiment": "negative",
                "risk_level": updated_risk,
                "requires_approval": True,
                "reason": updated_reason,
                "draft_response": updated_draft,
            }
        )

    return analysis
