"""Document tools for appointment management."""

import json
from langchain_core.tools import tool

# Temporary in-memory document storage
DOCUMENTS = {}


@tool
def generate_appointment_document(
    appointment_id: str,
    customer_name: str,
    appointment_date: str,
    appointment_time: str,
    restaurant_name: str,
) -> str:
    """Generate an appointment confirmation document."""

    if not all([
        appointment_id.strip(),
        customer_name.strip(),
        appointment_date.strip(),
        appointment_time.strip(),
        restaurant_name.strip(),
    ]):
        return "Error: All appointment details are required."

    if appointment_id in DOCUMENTS:
        return "Error: Document already exists for this appointment."

    document = {
        "appointment_id": appointment_id,
        "customer_name": customer_name,
        "appointment_date": appointment_date,
        "appointment_time": appointment_time,
        "restaurant_name": restaurant_name,
        "document_type": "Appointment Confirmation",
    }

    DOCUMENTS[appointment_id] = document

    return json.dumps(document)


@tool
def retrieve_appointment_document(appointment_id: str) -> str:
    """Retrieve an appointment confirmation document."""

    if not appointment_id.strip():
        return "Error: Appointment ID is required."

    document = DOCUMENTS.get(appointment_id)

    if not document:
        return "Document not found."

    return json.dumps(document)