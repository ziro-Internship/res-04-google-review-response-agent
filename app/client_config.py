
"""Load and validate the active ReviewAssist client configuration."""

import json
from pathlib import Path
from typing import Any

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config" / "client.yaml"
DEFAULT_RESTAURANTS_PATH = (
    PROJECT_ROOT / "data" / "generated" / "restaurants.json"
)


def load_client_config(
    config_path: str | Path = DEFAULT_CONFIG_PATH,
    restaurants_path: str | Path = DEFAULT_RESTAURANTS_PATH,
) -> dict[str, Any]:
    """Load client settings and verify the configured restaurant exists."""

    config_file = Path(config_path)
    restaurants_file = Path(restaurants_path)

    if not config_file.is_file():
        raise FileNotFoundError(
            f"Client configuration not found: {config_file}"
        )

    with config_file.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Client configuration must be a YAML mapping.")

    required_fields = (
        "client_name",
        "restaurant_id",
        "business_type",
        "city",
        "language",
        "timezone",
        "contact_hours",
        "currency",
        "needs_approval",
    )

    missing = [
        field for field in required_fields
        if field not in config or config[field] is None
    ]

    if missing:
        raise ValueError(
            f"Missing client configuration fields: {', '.join(missing)}"
        )

    for field in required_fields[:-1]:
        if not isinstance(config[field], str) or not config[field].strip():
            raise ValueError(
                f"Client configuration field '{field}' "
                "must be a non-empty string."
            )

    approvals = config["needs_approval"]

    if not isinstance(approvals, list) or not all(
        isinstance(action, str) and action.strip()
        for action in approvals
    ):
        raise ValueError(
            "'needs_approval' must be a list of action names."
        )

    if not restaurants_file.is_file():
        raise FileNotFoundError(
            f"Restaurant data not found: {restaurants_file}"
        )

    with restaurants_file.open("r", encoding="utf-8") as file:
        restaurants = json.load(file)

    if not isinstance(restaurants, list):
        raise ValueError("Restaurant data must contain a JSON list.")

    restaurant_ids = {
        str(item.get("restaurant_id", "")).strip().upper()
        for item in restaurants
        if isinstance(item, dict)
    }

    restaurant_id = config["restaurant_id"].strip().upper()

    if restaurant_id not in restaurant_ids:
        raise ValueError(
            f"Configured restaurant_id '{restaurant_id}' "
            "was not found in data/generated/restaurants.json."
        )

    config["restaurant_id"] = restaurant_id
    config["needs_approval"] = [
        action.strip() for action in approvals
    ]

    return config
