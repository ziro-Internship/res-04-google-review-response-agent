
"""Mock payment tools with Day 11 validation guardrails."""

import json
import math

from langchain_core.tools import tool

# Temporary in-memory payment storage
PAYMENTS = {}


@tool
def record_payment(
    customer_name: str,
    appointment_id: str,
    amount: float,
) -> str:
    """Record a mock payment after validating all inputs."""

    # Validate customer name
    if not isinstance(customer_name, str) or not customer_name.strip():
        return "Error: Valid customer name is required."

    # Validate appointment ID
    if not isinstance(appointment_id, str) or not appointment_id.strip():
        return "Error: Valid appointment ID is required."

    # Normalize text fields
    customer_name = customer_name.strip()
    appointment_id = appointment_id.strip()

    # Validate payment amount
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        return "Error: Payment amount must be numeric."

    if not math.isfinite(amount):
        return "Error: Payment amount must be finite."

    if amount <= 0:
        return "Error: Payment amount must be greater than zero."

    # Prevent duplicate payments
    if appointment_id in PAYMENTS:
        return "Error: Payment already exists for this appointment."

    # Create payment record
    payment = {
        "customer_name": customer_name,
        "appointment_id": appointment_id,
        "amount": amount,
        "status": "paid",
    }

    # Store payment
    PAYMENTS[appointment_id] = payment

    return json.dumps(payment)


@tool
def check_payment_status(appointment_id: str) -> str:
    """Check the payment status of an appointment."""

    # Validate appointment ID
    if not isinstance(appointment_id, str) or not appointment_id.strip():
        return "Error: Valid appointment ID is required."

    appointment_id = appointment_id.strip()

    # Retrieve payment
    payment = PAYMENTS.get(appointment_id)

    if not payment:
        return "Payment not found."

    return json.dumps(payment)
