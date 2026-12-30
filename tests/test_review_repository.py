
"""Tests for the synthetic review repository."""

from app.reviews.repository import (
    load_reviews,
    get_review,
    filter_reviews,
    get_review_statistics,
)


def test_load_reviews():
    reviews = load_reviews()

    assert len(reviews) == 200
    assert reviews[0]["review_id"] == "REV00001"


def test_get_review():
    review = get_review("REV00001")

    assert review is not None
    assert review["review_id"] == "REV00001"


def test_get_review_is_case_insensitive():
    review = get_review("rev00001")

    assert review is not None


def test_get_missing_review():
    assert get_review("INVALID_ID") is None


def test_filter_by_restaurant():
    reviews = filter_reviews(restaurant_id="REST001")

    assert len(reviews) == 41
    assert all(r["restaurant_id"] == "REST001" for r in reviews)


def test_filter_by_rating():
    reviews = filter_reviews(rating=5)

    assert reviews
    assert all(r["rating"] == 5 for r in reviews)


def test_search_review_text():
    reviews = filter_reviews(search="biryani")

    assert all(
        "biryani" in r["review_text"].lower()
        or "biryani" in r["reviewer_name"].lower()
        for r in reviews
    )


def test_review_statistics():
    stats = get_review_statistics("REST001")

    assert stats["total_reviews"] == 41
    assert stats["average_rating"] == 2.61
    assert sum(stats["rating_distribution"].values()) == 41
