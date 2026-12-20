from app.tools.messaging import (
    send_appointment_confirmation,
    send_appointment_reminder,
)


def test_appointment_confirmation():
    result = send_appointment_confirmation.invoke({
        "customer_name": "Sumanth",
        "appointment_date": "2026-12-21",
        "appointment_time": "10:00 AM",
        "restaurant_name": "Deccan Spice House",
    })

    assert "Sumanth" in result
    assert "confirmed" in result
    assert "Deccan Spice House" in result


def test_appointment_reminder():
    result = send_appointment_reminder.invoke({
        "customer_name": "Sumanth",
        "appointment_date": "2026-12-21",
        "appointment_time": "10:00 AM",
        "restaurant_name": "Deccan Spice House",
    })

    assert "Sumanth" in result
    assert "reminder" in result
    assert "Deccan Spice House" in result


def test_confirmation_missing_details():
    result = send_appointment_confirmation.invoke({
        "customer_name": "",
        "appointment_date": "2026-12-21",
        "appointment_time": "10:00 AM",
        "restaurant_name": "Deccan Spice House",
    })

    assert "Error" in result