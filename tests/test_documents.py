from app.tools.documents import (
    DOCUMENTS,
    generate_appointment_document,
    retrieve_appointment_document,
)


def setup_function():
    """Clear documents before every test."""
    DOCUMENTS.clear()


def test_generate_appointment_document():
    result = generate_appointment_document.invoke({
        "appointment_id": "APT001",
        "customer_name": "Sumanth",
        "appointment_date": "2026-12-22",
        "appointment_time": "11:00 AM",
        "restaurant_name": "Deccan Spice House",
    })

    assert "APT001" in result
    assert "Sumanth" in result
    assert "Appointment Confirmation" in result


def test_retrieve_appointment_document():
    generate_appointment_document.invoke({
        "appointment_id": "APT001",
        "customer_name": "Sumanth",
        "appointment_date": "2026-12-22",
        "appointment_time": "11:00 AM",
        "restaurant_name": "Deccan Spice House",
    })

    result = retrieve_appointment_document.invoke({
        "appointment_id": "APT001",
    })

    assert "Sumanth" in result
    assert "Deccan Spice House" in result


def test_document_not_found():
    result = retrieve_appointment_document.invoke({
        "appointment_id": "UNKNOWN001",
    })

    assert result == "Document not found."


def test_missing_appointment_details():
    result = generate_appointment_document.invoke({
        "appointment_id": "",
        "customer_name": "Sumanth",
        "appointment_date": "2026-12-22",
        "appointment_time": "11:00 AM",
        "restaurant_name": "Deccan Spice House",
    })

    assert "Error" in result


def test_duplicate_document():
    generate_appointment_document.invoke({
        "appointment_id": "APT001",
        "customer_name": "Sumanth",
        "appointment_date": "2026-12-22",
        "appointment_time": "11:00 AM",
        "restaurant_name": "Deccan Spice House",
    })

    result = generate_appointment_document.invoke({
        "appointment_id": "APT001",
        "customer_name": "Rahul",
        "appointment_date": "2026-12-23",
        "appointment_time": "12:00 PM",
        "restaurant_name": "Deccan Spice House",
    })

    assert "already exists" in result