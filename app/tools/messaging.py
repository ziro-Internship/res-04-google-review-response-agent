"""Messaging tools for appointment confirmations and reminders."""

from langchain_core.tools import tool


@tool
def send_appointment_confirmation(
    customer_name: str,
    appointment_date: str,
    appointment_time: str,
    restaurant_name: str,
) -> str:
    """Generate an appointment confirmation message for a customer."""

    if not all([
        customer_name.strip(),
        appointment_date.strip(),
        appointment_time.strip(),
        restaurant_name.strip(),
    ]):
        return "Error: All appointment details are required."

    message = (
        f"Hello {customer_name}, your appointment at {restaurant_name} "
        f"has been confirmed for {appointment_date} at {appointment_time}. "
        "Thank you!"
    )

    return message


@tool
def send_appointment_reminder(
    customer_name: str,
    appointment_date: str,
    appointment_time: str,
    restaurant_name: str,
) -> str:
    """Generate an appointment reminder message for a customer."""

    if not all([
        customer_name.strip(),
        appointment_date.strip(),
        appointment_time.strip(),
        restaurant_name.strip(),
    ]):
        return "Error: All appointment details are required."

    message = (
        f"Hello {customer_name}, this is a reminder about your appointment "
        f"at {restaurant_name} on {appointment_date} at {appointment_time}. "
        "We look forward to seeing you!"
    )

    return message