
"""Review Management UI for the ReviewAssist Streamlit dashboard."""

import logging

import streamlit as st

from app.llm import get_llm
from app.rag.retriever import retrieve_guidelines
from app.reviews.repository import (
    filter_reviews,
    get_review_statistics,
)
from app.structured_output import analyze_review


logger = logging.getLogger(__name__)


@st.cache_resource
def get_review_llm():
    """Reuse one model instance across Streamlit reruns."""
    return get_llm()


def render_ai_review_analysis(
    selected_review: dict,
    restaurant_id: str,
) -> None:
    """Analyze a selected review and generate a guideline-based draft."""

    review_id = selected_review.get("review_id", "unknown")
    review_text = selected_review.get("review_text", "").strip()

    st.markdown("---")
    st.subheader("AI Review Analysis")

    st.caption(
        "Analyze customer feedback, identify risks and generate "
        "a restaurant-specific response draft."
    )

    if not review_text:
        st.warning("This review does not contain any text to analyze.")
        return

    if st.button(
        "Analyze Selected Review",
        type="primary",
        key=f"analyze_review_{review_id}",
    ):
        try:
            with st.spinner(
                "Analyzing review and retrieving brand guidelines..."
            ):
                guidelines = retrieve_guidelines(
                    restaurant_id=restaurant_id,
                    query=review_text,
                )

                analysis = analyze_review(
                    review_text=review_text,
                    model=get_review_llm(),
                    guidelines=guidelines,
                )

                st.session_state["review_analysis"] = {
                    "review_id": review_id,
                    "restaurant_id": restaurant_id,
                    "analysis": analysis,
                    "guidelines": guidelines,
                }

        except Exception:
            logger.exception(
                "Unexpected error while analyzing review %s",
                review_id,
            )

            st.error(
                "Unable to analyze this review right now. "
                "Please try again."
            )

            st.info(
                "The analysis service is temporarily unavailable. "
                "Please contact the administrator if the issue persists."
            )

    result = st.session_state.get("review_analysis")

    # Only display analysis belonging to the currently selected review.
    if not result:
        st.info("Select a review and click Analyze Selected Review.")
        return

    if (
        result["review_id"] != review_id
        or result["restaurant_id"] != restaurant_id
    ):
        st.info("Click Analyze Selected Review to analyze this review.")
        return

    analysis = result["analysis"]

    st.markdown("### Analysis Results")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Sentiment",
        analysis.sentiment.capitalize(),
    )

    col2.metric(
        "Risk Level",
        analysis.risk_level.capitalize(),
    )

    col3.metric(
        "Human Approval",
        "Required" if analysis.requires_approval else "Not Required",
    )

    st.markdown("**Analysis Explanation**")
    st.write(analysis.reason)

    # Escalation alerts for serious issues.
    if analysis.risk_level == "critical":
        st.error(
            "CRITICAL FOOD-SAFETY ALERT: Escalate this review to "
            "restaurant management immediately. Do not send an "
            "automated response."
        )

    elif analysis.risk_level == "high":
        st.warning(
            "HIGH-RISK REVIEW: This feedback may involve hygiene "
            "or another serious concern. Management should review "
            "it before responding."
        )

    elif analysis.requires_approval:
        st.warning(
            "Human approval is required before this response "
            "can proceed."
        )

    st.markdown("---")
    st.markdown("### AI-Generated Response Draft")

    st.text_area(
        "Review response",
        value=analysis.draft_response,
        height=160,
        key=f"draft_response_{review_id}",
    )

    st.caption(
        "This is an AI-generated draft for human review only. "
        "It has not been published or sent to Google."
    )

    with st.expander("Retrieved Restaurant Brand Guidelines"):
        if result["guidelines"]:
            st.text(result["guidelines"])
        else:
            st.info(
                "No restaurant-specific guidelines were found. "
                "The analysis used the available model instructions."
            )


def render_review_queue(restaurant_id: str) -> None:
    """Render synthetic review statistics, filters and review details."""

    st.markdown("---")
    st.header("Review Management")
    st.caption(
        "Monitor customer feedback, explore review trends and "
        "select reviews for AI-powered analysis."
    )

    # --------------------------------------------------
    # REVIEW STATISTICS
    # --------------------------------------------------

    stats = get_review_statistics(restaurant_id)

    total = stats["total_reviews"]
    average = stats["average_rating"]
    rating_counts = stats["rating_distribution"]

    four_five_star_count = rating_counts[4] + rating_counts[5]
    low_rating_count = rating_counts[1] + rating_counts[2]

    metric1, metric2, metric3, metric4 = st.columns(4)

    metric1.metric("Total Reviews", total)
    metric2.metric("Average Rating", f"{average:.2f} / 5")
    metric3.metric("4–5 Star Reviews", four_five_star_count)
    metric4.metric("Low Ratings (1–2)", low_rating_count)

    # --------------------------------------------------
    # RATING DISTRIBUTION
    # --------------------------------------------------

    with st.expander("View rating distribution", expanded=False):
        for stars in range(5, 0, -1):
            count = rating_counts[stars]
            percentage = count / total if total else 0

            st.write(f"**{stars} Star** — {count} reviews")
            st.progress(percentage)

    st.divider()

    # --------------------------------------------------
    # REVIEW FILTERS
    # --------------------------------------------------

    st.subheader("Customer Review Queue")

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:
        selected_rating = st.selectbox(
            "Filter by star rating",
            options=["All ratings", 1, 2, 3, 4, 5],
            format_func=lambda value: (
                value if isinstance(value, str)
                else f"{value} Star"
            ),
            key="review_rating_filter",
        )

    with filter_col2:
        search_query = st.text_input(
            "Search reviews or ask a question",
            placeholder="e.g. Find negative customer reviews...",
            help=(
                "Try natural-language searches for positive reviews, "
                "negative reviews, star ratings, food complaints "
                "or recent complaints."
            ),
            key="review_search",
        )

    st.caption(
        "You can search using normal keywords or natural-language questions."
    )

    rating_filter = (
        None if selected_rating == "All ratings"
        else selected_rating
    )

    reviews = filter_reviews(
        restaurant_id=restaurant_id,
        rating=rating_filter,
        search=search_query,
    )

    st.caption(f"Showing {len(reviews)} matching reviews")

    if not reviews:
        st.info("No reviews match your current filters.")
        st.session_state.pop("selected_review", None)
        return

    # --------------------------------------------------
    # REVIEW LIST
    # --------------------------------------------------

    review_options = {
        (
            f'{review.get("review_id", "Unknown")} | '
            f'{review.get("reviewer_name", "Customer")} | '
            f'{review.get("rating", 0)} Stars'
        ): review
        for review in reviews
    }

    selected_label = st.selectbox(
        "Select a customer review",
        options=list(review_options.keys()),
        key="selected_review_label",
    )

    selected_review = review_options[selected_label]

    # --------------------------------------------------
    # SELECTED REVIEW DETAILS
    # --------------------------------------------------

    st.markdown("### Selected Review")

    with st.container(border=True):
        review_col1, review_col2 = st.columns(2)

        with review_col1:
            st.markdown(
                f'**Reviewer:** '
                f'{selected_review.get("reviewer_name", "Customer")}'
            )

            st.markdown(
                f'**Review ID:** '
                f'{selected_review.get("review_id", "N/A")}'
            )

            st.markdown(
                f'**Restaurant:** '
                f'{selected_review.get("restaurant_id", "N/A")}'
            )

        with review_col2:
            rating = selected_review.get("rating", 0)

            st.markdown(
                f'**Rating:** {"⭐" * rating} ({rating}/5)'
            )

            st.markdown(
                f'**Date:** '
                f'{selected_review.get("review_date", "N/A")}'
            )

            st.markdown(
                f'**Language:** '
                f'{selected_review.get("language", "N/A")}'
            )

        st.divider()

        st.markdown("**Customer Feedback**")

        st.write(
            selected_review.get(
                "review_text",
                "No review text available.",
            )
        )

    # --------------------------------------------------
    # SAVE SELECTED REVIEW
    # --------------------------------------------------

    st.session_state["selected_review"] = selected_review

    # --------------------------------------------------
    # AI ANALYSIS AND RESPONSE DRAFT
    # --------------------------------------------------

    render_ai_review_analysis(
        selected_review=selected_review,
        restaurant_id=restaurant_id,
    )

    # --------------------------------------------------
    # DATASET INFORMATION
    # --------------------------------------------------

    st.caption(
        "Synthetic demonstration dataset | "
        "No live Google reviews are accessed or published."
    )
