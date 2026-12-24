
import math

from app.tools.payments import (
    record_payment,
    check_payment_status,
    PAYMENTS,
)


def setup_function():
    """Clear payment storage before every test."""
    PAYMENTS.clear()


def test_record_payment():
    result = record_payment.invoke({
        "customer_name": "Sumanth",
        "appointment_id": "APT001",
        "amount": 500,
    })

    assert "Sumanth" in result
    assert "APT001" in result
    assert "paid" in result


def test_check_payment_status():
    record_payment.invoke({
        "customer_name": "Sumanth",
        "appointment_id": "APT002",
        "amount": 500,
    })

    result = check_payment_status.invoke({
        "appointment_id": "APT002",
    })

    assert "paid" in result
    assert "500" in result


def test_payment_not_found():
    result = check_payment_status.invoke({
        "appointment_id": "UNKNOWN001",
    })

    assert result == "Payment not found."


def test_invalid_payment_amount():
    result = record_payment.invoke({
        "customer_name": "Sumanth",
        "appointment_id": "APT003",
        "amount": -100,
    })

    assert "Error" in result


def test_zero_payment_rejected():
    result = record_payment.invoke({
        "customer_name": "Sumanth",
        "appointment_id": "APT004",
        "amount": 0,
    })

    assert "Error" in result


def test_nan_payment_rejected():
    result = record_payment.invoke({
        "customer_name": "Sumanth",
        "appointment_id": "APT005",
        "amount": float("nan"),
    })

    assert "finite" in result


def test_infinite_payment_rejected():
    result = record_payment.invoke({
        "customer_name": "Sumanth",
        "appointment_id": "APT006",
        "amount": float("inf"),
    })

    assert "finite" in result


def test_duplicate_payment_rejected():
    record_payment.invoke({
        "customer_name": "Sumanth",
        "appointment_id": "APT007",
        "amount": 500,
    })

    result = record_payment.invoke({
        "customer_name": "Sumanth",
        "appointment_id": "APT007",
        "amount": 500,
    })

    assert "already exists" in result


def test_empty_customer_name_rejected():
    result = record_payment.invoke({
        "customer_name": "   ",
        "appointment_id": "APT008",
        "amount": 500,
    })

    assert "Error" in result


def test_empty_appointment_id_rejected():
    result = record_payment.invoke({
        "customer_name": "Sumanth",
        "appointment_id": "   ",
        "amount": 500,
    })

    assert "Error" in result
