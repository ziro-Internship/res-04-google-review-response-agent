"""Mock calendar tools for appointment management."""

import json
from langchain_core.tools import tool

# Temporary appointment storage
APPOINTMENTS = {}


@tool
def check_availability(appointment_date: str, appointment_time: str) -> str:
    """Check whether a date and time are available for an appointment."""

    if not appointment_date.strip() or not appointment_time.strip():
        return "Error: Date and time are required."

    for appointment in APPOINTMENTS.values():
        if (
            appointment["appointment_date"] == appointment_date
            and appointment["appointment_time"] == appointment_time
            and appointment["status"] == "confirmed"
        ):
            return "Time slot is already booked."

    return "Time slot is available."


@tool
def create_appointment(
    appointment_id: str,
    customer_name: str,
    appointment_date: str,
    appointment_time: str,
) -> str:
    """Create a new appointment."""

    if not all([
        appointment_id.strip(),
        customer_name.strip(),
        appointment_date.strip(),
        appointment_time.strip(),
    ]):
        return "Error: All appointment details are required."

    if appointment_id in APPOINTMENTS:
        return "Error: Appointment ID already exists."

    availability = check_availability.invoke({
        "appointment_date": appointment_date,
        "appointment_time": appointment_time,
    })

    if availability != "Time slot is available.":
        return availability

    appointment = {
        "appointment_id": appointment_id,
        "customer_name": customer_name,
        "appointment_date": appointment_date,
        "appointment_time": appointment_time,
        "status": "confirmed",
    }

    APPOINTMENTS[appointment_id] = appointment

    return json.dumps(appointment)


@tool
def update_appointment(
    appointment_id: str,
    appointment_date: str,
    appointment_time: str,
) -> str:
    """Update the date and time of an existing appointment."""

    if not appointment_id.strip():
        return "Error: Appointment ID is required."

    appointment = APPOINTMENTS.get(appointment_id)

    if not appointment or appointment["status"] != "confirmed":
        return "Appointment not found or already cancelled."

    if not appointment_date.strip() or not appointment_time.strip():
        return "Error: New date and time are required."

    availability = check_availability.invoke({
        "appointment_date": appointment_date,
        "appointment_time": appointment_time,
    })

    if availability != "Time slot is available.":
        # Allow keeping the existing time slot.
        if not (
            appointment["appointment_date"] == appointment_date
            and appointment["appointment_time"] == appointment_time
        ):
            return availability

    appointment["appointment_date"] = appointment_date
    appointment["appointment_time"] = appointment_time

    return json.dumps(appointment)


@tool
def cancel_appointment(appointment_id: str) -> str:
    """Cancel an existing appointment."""

    if not appointment_id.strip():
        return "Error: Appointment ID is required."

    appointment = APPOINTMENTS.get(appointment_id)

    if not appointment:
        return "Appointment not found."

    if appointment["status"] == "cancelled":
        return "Appointment is already cancelled."

    appointment["status"] = "cancelled"

    return json.dumps(appointment)