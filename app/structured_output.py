"""Structured output support for review analysis."""

from app.schemas.review import ReviewAnalysis
from app.llm import get_llm


def analyze_review(review_text: str) -> ReviewAnalysis:
    """Analyze a customer review and return validated structured output."""

    if not review_text or not review_text.strip():
        raise ValueError("Review text cannot be empty.")

    model = get_llm()

    if not hasattr(model, "with_structured_output"):
        raise NotImplementedError(
            "Structured output requires a configured LangChain chat model."
        )

    structured_model = model.with_structured_output(ReviewAnalysis)

    return structured_model.invoke(
        f"""Analyze this restaurant customer review.

Review:
{review_text}

Classify its sentiment and risk level. Set requires_approval to true
for serious complaints involving food safety, hygiene, or customer incidents.
Write a personalized and professional draft response."""
    )