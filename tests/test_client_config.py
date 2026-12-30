
import json

import pytest
import yaml

from app.client_config import load_client_config


def create_test_files(tmp_path, config):
    config_path = tmp_path / "client.yaml"
    restaurants_path = tmp_path / "restaurants.json"

    config_path.write_text(
        yaml.safe_dump(config),
        encoding="utf-8",
    )

    restaurants_path.write_text(
        json.dumps([
            {
                "restaurant_id": "REST001",
                "name": "Deccan Spice House",
            },
            {
                "restaurant_id": "REST002",
                "name": "Urban Bites Cafe",
            },
        ]),
        encoding="utf-8",
    )

    return config_path, restaurants_path


def test_load_deccan_spice_house(tmp_path):
    config = {
        "client_name": "Deccan Spice House",
        "restaurant_id": "REST001",
        "business_type": "Restaurant",
        "city": "Hyderabad",
        "language": "en",
        "timezone": "Asia/Kolkata",
        "contact_hours": "09:00-21:00",
        "currency": "INR",
        "needs_approval": ["send_message"],
    }

    config_path, restaurants_path = create_test_files(
        tmp_path, config
    )

    result = load_client_config(config_path, restaurants_path)

    assert result["client_name"] == "Deccan Spice House"
    assert result["restaurant_id"] == "REST001"


def test_swap_to_urban_bites_cafe(tmp_path):
    config = {
        "client_name": "Urban Bites Cafe",
        "restaurant_id": "REST002",
        "business_type": "Cafe",
        "city": "Bengaluru",
        "language": "en",
        "timezone": "Asia/Kolkata",
        "contact_hours": "09:00-21:00",
        "currency": "INR",
        "needs_approval": ["send_message"],
    }

    config_path, restaurants_path = create_test_files(
        tmp_path, config
    )

    result = load_client_config(config_path, restaurants_path)

    assert result["client_name"] == "Urban Bites Cafe"
    assert result["restaurant_id"] == "REST002"
    assert result["city"] == "Bengaluru"


def test_reject_unknown_restaurant(tmp_path):
    config = {
        "client_name": "Unknown Client",
        "restaurant_id": "REST999",
        "business_type": "Restaurant",
        "city": "Hyderabad",
        "language": "en",
        "timezone": "Asia/Kolkata",
        "contact_hours": "09:00-21:00",
        "currency": "INR",
        "needs_approval": ["send_message"],
    }

    config_path, restaurants_path = create_test_files(
        tmp_path, config
    )

    with pytest.raises(ValueError, match="was not found"):
        load_client_config(config_path, restaurants_path)


def test_reject_missing_required_field(tmp_path):
    config = {
        "client_name": "Incomplete Client",
        "restaurant_id": "REST001",
    }

    config_path, restaurants_path = create_test_files(
        tmp_path, config
    )

    with pytest.raises(ValueError, match="Missing client configuration"):
        load_client_config(config_path, restaurants_path)
