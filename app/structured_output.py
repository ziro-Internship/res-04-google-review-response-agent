
"""Structured output support for restaurant review analysis."""

import logging
import re

from app.llm import get_llm
from app.schemas.review import ReviewAnalysis


logger = logging.getLogger(__name__)


FOOD_SAFETY_TERMS = (
    "plastic",
    "glass",
    "metal",
    "foreign object",
    "piece of wire",
    "food poisoning",
    "foodborne illness",
    "food-borne illness",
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
    "became sick after eating",
    "got sick after eating",
    "fell sick after eating",
    "ill after eating",
    "illness after eating",
    "vomiting after eating",
    "diarrhea after eating",
    "diarrhoea after eating",
)

HYGIENE_TERMS = (
    "unhygienic",
    "hygiene",
    "dirty kitchen",
    "dirty restaurant",
    "dirty utensils",
    "dirty table",
    "dirty tables",
    "tables were dirty",
    "table was dirty",
    "unclean",
    "hair in",
    "hair in food",
    "hair found in food",
    "hair found in my food",
    "hair in rice",
    "hair found in rice",
    "hair found in my rice",
    "hair in my rice",
    "hair in my meal",
    "hair found in my meal",
    "hair in my dish",
    "hair found in my dish",
    "hair in my plate",
    "hair found in my plate",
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
    "late",
    "delayed",
    "delay",
    "unhelpful",
    "waited",
    "waiting",
    "overcrowded",
    "overpriced",
    "expensive",
    "not satisfied",
    "not happy",
    "not helpful",
    "not worth",
    "could be better",
    "poor service",
    "bad service",
    "long wait",
    "long waiting time",
    "staff behavior",
    "staff attitude",
    "unprofessional",
    "disrespectful",
    *FOOD_SAFETY_TERMS,
    *HYGIENE_TERMS,
)

POSITIVE_TERMS = (
    "excellent",
    "amazing",
    "awesome",
    "great",
    "good",
    "delicious",
    "friendly",
    "wonderful",
    "fantastic",
    "love",
    "loved",
    "perfect",
    "tasty",
)

NEUTRAL_TERMS = (
    "okay",
    "ok",
    "nothing special",
    "average",
    "ordinary",
    "decent",
    "not bad",
    "so so",
    "so-so",
    "neither good nor bad",
)


# Safe response for serious concerns.
# Avoids unverified promises, contact details, compensation,
# investigation claims, and future commitments.
SERIOUS_CONCERN_DRAFT = (
    "Thank you for bringing this concern to our attention. "
    "We sincerely apologize for your experience. "
    "We take food safety and hygiene seriously. "
    "This concern requires review by restaurant management "
    "before a response can be finalized. "
    "Thank you for giving us the opportunity to review your feedback."
)


def _contains_term(text: str, terms: tuple[str, ...]) -> bool:
    """Check for relevant whole words or phrases in review text."""

    normalized = re.sub(r"\s+", " ", text.lower()).strip()

    for term in terms:
        pattern = r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)"

        if re.search(pattern, normalized):
            return True

    return False


def _has_hair_complaint(text: str) -> bool:
    """Detect hair-related food hygiene complaints."""

    normalized = re.sub(r"\s+", " ", text.lower()).strip()

    patterns = (
        r"\bhair\s+(?:was\s+)?(?:found\s+)?in\s+(?:my\s+)?[a-z]+\b",
        r"\b(?:i|we)\s+found\s+(?:a\s+)?hair\b",
    )

    return any(re.search(pattern, normalized) for pattern in patterns)


def _rule_based_analysis(review_text: str) -> ReviewAnalysis:
    """Provide local analysis when the LLM is unavailable."""

    safety_issue = _contains_term(review_text, FOOD_SAFETY_TERMS)

    hygiene_issue = (
        _contains_term(review_text, HYGIENE_TERMS)
        or _has_hair_complaint(review_text)
    )

    is_negative = _contains_term(review_text, NEGATIVE_TERMS)
    is_positive = _contains_term(review_text, POSITIVE_TERMS)
    is_neutral = _contains_term(review_text, NEUTRAL_TERMS)

    if safety_issue:
        sentiment = "negative"
        risk_level = "critical"
        requires_approval = True
        reason = (
            "The review mentions a potential food-safety or "
            "customer-health concern. Human approval is required."
        )

    elif hygiene_issue:
        sentiment = "negative"
        risk_level = "high"
        requires_approval = True
        reason = (
            "The review mentions a hygiene or customer-safety concern. "
            "Human approval is required."
        )

    elif is_negative:
        sentiment = "negative"
        risk_level = "medium"
        requires_approval = False
        reason = "The review contains negative customer feedback."

    elif is_neutral:
        sentiment = "neutral"
        risk_level = "low"
        requires_approval = False
        reason = "The review contains neutral customer feedback."

    elif is_positive:
        sentiment = "positive"
        risk_level = "low"
        requires_approval = False
        reason = "Positive customer feedback."

    else:
        sentiment = "neutral"
        risk_level = "low"
        requires_approval = False
        reason = "No serious safety concern was identified."

    if requires_approval:
        draft_response = SERIOUS_CONCERN_DRAFT

    elif sentiment == "positive":
        draft_response = (
            "Thank you so much for your wonderful feedback! "
            "We're delighted to hear that you enjoyed your experience. "
            "We truly appreciate your support and hope to welcome "
            "you back soon."
        )

    elif sentiment == "neutral":
        draft_response = (
            "Thank you for sharing your feedback with us. "
            "We appreciate you taking the time to share your experience. "
            "Your comments help us understand how we can improve."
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


def _apply_safety_overrides(
    analysis: ReviewAnalysis,
    review_text: str,
) -> ReviewAnalysis:
    """Enforce deterministic safety and sentiment rules."""

    safety_issue = _contains_term(review_text, FOOD_SAFETY_TERMS)

    hygiene_issue = (
        _contains_term(review_text, HYGIENE_TERMS)
        or _has_hair_complaint(review_text)
    )

    negative_feedback = _contains_term(review_text, NEGATIVE_TERMS)
    positive_feedback = _contains_term(review_text, POSITIVE_TERMS)
    neutral_feedback = _contains_term(review_text, NEUTRAL_TERMS)

    if safety_issue:
        return analysis.model_copy(
            update={
                "sentiment": "negative",
                "risk_level": "critical",
                "requires_approval": True,
                "reason": (
                    "The review mentions a potential food-safety or "
                    "customer-health concern. Human approval is required."
                ),
                "draft_response": SERIOUS_CONCERN_DRAFT,
            }
        )

    if hygiene_issue:
        return analysis.model_copy(
            update={
                "sentiment": "negative",
                "risk_level": "high",
                "requires_approval": True,
                "reason": (
                    "The review mentions a hygiene or customer-safety "
                    "concern. Human approval is required."
                ),
                "draft_response": SERIOUS_CONCERN_DRAFT,
            }
        )

    if negative_feedback:
        return analysis.model_copy(
            update={
                "sentiment": "negative",
                "risk_level": "medium",
                "requires_approval": False,
                "reason": (
                    "The review contains negative customer feedback "
                    "about the restaurant experience."
                ),
            }
        )

    if neutral_feedback:
        return analysis.model_copy(
            update={
                "sentiment": "neutral",
                "risk_level": "low",
                "requires_approval": False,
                "reason": "The review contains neutral customer feedback.",
            }
        )

    if positive_feedback:
        return analysis.model_copy(
            update={
                "sentiment": "positive",
                "risk_level": "low",
                "requires_approval": False,
                "reason": (
                    "Positive customer feedback with no serious concerns."
                ),
            }
        )

    return analysis


def analyze_review(
    review_text: str,
    model=None,
    config=None,
    guidelines: str = "",
) -> ReviewAnalysis:
    """Analyze a customer review with automatic local fallback."""

    if not review_text or not review_text.strip():
        raise ValueError("Review text cannot be empty.")

    # Get the configured model.
    try:
        active_model = model if model is not None else get_llm()
    except Exception:
        logger.exception(
            "Unable to initialize the LLM. Using rule-based analysis."
        )
        return _rule_based_analysis(review_text)

    # Models without structured output use local analysis.
    if not hasattr(active_model, "with_structured_output"):
        logger.warning(
            "Structured output is unavailable. Using rule-based analysis."
        )
        return _rule_based_analysis(review_text)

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

Classification rules:
- Ordinary complaints about slow service, rude staff, late delivery,
  waiting time, or poor service are negative and medium risk.
- Ordinary negative feedback does not require human approval.
- Food safety and serious customer-health complaints are critical
  and require human approval.
- Hygiene complaints are high risk and require human approval.
- Finding hair in food is a hygiene complaint, even when the
  food name is misspelled or the wording is informal.
- Neutral feedback such as "okay", "average", and
  "nothing special" should be classified as neutral and low risk.
- When positive and negative feedback appear together,
  negative sentiment takes priority.

Important response rules:
- Acknowledge the specific positive and negative feedback.
- Do not invent restaurant facts, phone numbers, email addresses,
  or contact details.
- Do not promise compensation.
- Do not claim an investigation has happened or will happen.
- Do not promise customer contact or future updates.
- Do not claim that corrective action has been taken.
- Do not invent actions or commitments on behalf of the restaurant.
- Serious safety and hygiene concerns must require human approval.
"""

    # Attempt AI analysis. Any model/API/validation failure triggers fallback.
    try:
        structured_model = active_model.with_structured_output(
            ReviewAnalysis
        )

        if config:
            analysis = structured_model.invoke(prompt, config=config)
        else:
            analysis = structured_model.invoke(prompt)

        if isinstance(analysis, dict):
            analysis = ReviewAnalysis.model_validate(analysis)

        elif not isinstance(analysis, ReviewAnalysis):
            analysis = ReviewAnalysis.model_validate(analysis)

    except Exception:
        logger.exception(
            "LLM review analysis failed. "
            "Switching to rule-based analysis."
        )
        return _rule_based_analysis(review_text)

    # Apply deterministic safety rules even when the LLM succeeds.
    return _apply_safety_overrides(
        analysis=analysis,
        review_text=review_text,
    )
