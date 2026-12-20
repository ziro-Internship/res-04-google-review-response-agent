import json

from app.tools.example_tool import lookup_record, send_message
from app.tools.database import database_lookup
from app.tools.search import search_restaurants

import app.tools.database as database_module
import app.tools.search as search_module


# Sample restaurant data for testing
SAMPLE_RESTAURANTS = [
    {
        "restaurant_id": "REST001",
        "name": "Deccan Spice House",
        "city": "Hyderabad",
        "area": "Madhapur",
    },
    {
        "restaurant_id": "REST002",
        "name": "Urban Bites Cafe",
        "city": "Bengaluru",
        "area": "Indiranagar",
    },
    {
        "restaurant_id": "REST003",
        "name": "The Chai Corner",
        "city": "Hyderabad",
        "area": "Kukatpally",
    },
]


# Existing tests

def test_lookup_finds_by_city():
    hits = json.loads(lookup_record.invoke({"query": "Hyderabad"}))
    assert hits
    assert all(h["city"] == "Hyderabad" for h in hits)
    assert len(hits) <= 5


def test_lookup_empty_query_returns_nothing():
    assert lookup_record.invoke({"query": "  "}) == "[]"


def test_send_message_is_demo_only():
    assert "(demo)" in send_message.invoke({
        "to": "Ravi",
        "text": "hello",
    })


# Database lookup tests

def test_database_lookup_finds_restaurant(monkeypatch):
    monkeypatch.setattr(
        database_module,
        "_records",
        lambda: SAMPLE_RESTAURANTS,
    )

    result = json.loads(
        database_lookup.invoke({"restaurant_id": "REST001"})
    )

    assert result["name"] == "Deccan Spice House"


def test_database_lookup_case_insensitive(monkeypatch):
    monkeypatch.setattr(
        database_module,
        "_records",
        lambda: SAMPLE_RESTAURANTS,
    )

    result = database_lookup.invoke({
        "restaurant_id": "rest001"
    })

    assert "Deccan Spice House" in result


def test_database_lookup_not_found(monkeypatch):
    monkeypatch.setattr(
        database_module,
        "_records",
        lambda: SAMPLE_RESTAURANTS,
    )

    result = database_lookup.invoke({
        "restaurant_id": "REST999"
    })

    assert result == "Restaurant not found."


def test_database_lookup_empty_id():
    result = database_lookup.invoke({
        "restaurant_id": " "
    })

    assert result == "Restaurant ID is required."


# Restaurant search tests

def test_search_restaurants_by_name(monkeypatch):
    monkeypatch.setattr(
        search_module,
        "_records",
        lambda: SAMPLE_RESTAURANTS,
    )

    results = json.loads(
        search_restaurants.invoke({"query": "Deccan"})
    )

    assert len(results) == 1
    assert results[0]["name"] == "Deccan Spice House"


def test_search_restaurants_by_city(monkeypatch):
    monkeypatch.setattr(
        search_module,
        "_records",
        lambda: SAMPLE_RESTAURANTS,
    )

    results = json.loads(
        search_restaurants.invoke({"query": "Hyderabad"})
    )

    assert len(results) == 2


def test_search_restaurants_by_area(monkeypatch):
    monkeypatch.setattr(
        search_module,
        "_records",
        lambda: SAMPLE_RESTAURANTS,
    )

    results = json.loads(
        search_restaurants.invoke({"query": "Kukatpally"})
    )

    assert len(results) == 1
    assert results[0]["name"] == "The Chai Corner"


def test_search_empty_query():
    result = search_restaurants.invoke({"query": " "})

    assert result == "[]"


def test_search_returns_maximum_five_results(monkeypatch):
    restaurants = [
        {
            "restaurant_id": f"REST{i:03}",
            "name": f"Restaurant {i}",
            "city": "Hyderabad",
            "area": "Madhapur",
        }
        for i in range(1, 8)
    ]

    monkeypatch.setattr(
        search_module,
        "_records",
        lambda: restaurants,
    )

    results = json.loads(
        search_restaurants.invoke({"query": "Hyderabad"})
    )

    assert len(results) == 5