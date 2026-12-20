from app.tools.calendar import (
    APPOINTMENTS,
    check_availability,
    create_appointment,
    update_appointment,
    cancel_appointment,
)


def setup_function():
    """Clear appointments before every test."""
    APPOINTMENTS.clear()


def test_check_availability():
    result = check_availability.invoke({
        "appointment_date": "2026-12-22",
        "appointment_time": "11:00 AM",
    })

    assert result == "Time slot is available."


def test_create_appointment():
    result = create_appointment.invoke({
        "appointment_id": "APT001",
        "customer_name": "Sumanth",
        "appointment_date": "2026-12-22",
        "appointment_time": "11:00 AM",
    })

    assert "APT001" in result
    assert "confirmed" in result


def test_prevent_double_booking():
    create_appointment.invoke({
        "appointment_id": "APT001",
        "customer_name": "Sumanth",
        "appointment_date": "2026-12-22",
        "appointment_time": "11:00 AM",
    })

    result = create_appointment.invoke({
        "appointment_id": "APT002",
        "customer_name": "Rahul",
        "appointment_date": "2026-12-22",
        "appointment_time": "11:00 AM",
    })

    assert result == "Time slot is already booked."


def test_update_appointment():
    create_appointment.invoke({
        "appointment_id": "APT001",
        "customer_name": "Sumanth",
        "appointment_date": "2026-12-22",
        "appointment_time": "11:00 AM",
    })

    result = update_appointment.invoke({
        "appointment_id": "APT001",
        "appointment_date": "2026-12-23",
        "appointment_time": "12:00 PM",
    })

    assert "2026-12-23" in result
    assert "12:00 PM" in result


def test_cancel_appointment():
    create_appointment.invoke({
        "appointment_id": "APT001",
        "customer_name": "Sumanth",
        "appointment_date": "2026-12-22",
        "appointment_time": "11:00 AM",
    })

    result = cancel_appointment.invoke({
        "appointment_id": "APT001",
    })

    assert "cancelled" in result


def test_appointment_not_found():
    result = cancel_appointment.invoke({
        "appointment_id": "UNKNOWN001",
    })

    assert result == "Appointment not found."