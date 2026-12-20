"""Mock payment tools for appointment management."""

import json
from langchain_core.tools import tool

# Temporary in-memory payment storage
PAYMENTS = {}


@tool
def record_payment(
    customer_name: str,
    appointment_id: str,
    amount: float,
) -> str:
    """Record a mock payment for a customer appointment."""

    if not customer_name.strip() or not appointment_id.strip():
        return "Error: Customer name and appointment ID are required."

    if amount <= 0:
        return "Error: Payment amount must be greater than zero."

    payment = {
        "customer_name": customer_name,
        "appointment_id": appointment_id,
        "amount": amount,
        "status": "paid",
    }

    PAYMENTS[appointment_id] = payment

    return json.dumps(payment)


@tool
def check_payment_status(appointment_id: str) -> str:
    """Check the payment status of an appointment."""

    if not appointment_id.strip():
        return "Error: Appointment ID is required."

    payment = PAYMENTS.get(appointment_id)

    if not payment:
        return "Payment not found."

    return json.dumps(payment)