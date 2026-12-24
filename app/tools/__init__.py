"""Your agent's tools (Days 6-7)."""

from app.tools.example_tool import lookup_record, send_message
from app.tools.database import database_lookup
from app.tools.search import search_restaurants

# Day 7 tools
from app.tools.messaging import (
    send_appointment_confirmation,
    send_appointment_reminder,
)

from app.tools.payments import (
    record_payment,
    check_payment_status,
)

from app.tools.calendar import (
    check_availability,
    create_appointment,
    update_appointment,
    cancel_appointment,
)

from app.tools.documents import (
    generate_appointment_document,
    retrieve_appointment_document,
)

TOOLS = [
    # Day 6 tools
    lookup_record,
    send_message,
    database_lookup,
    search_restaurants,

    # Day 7 messaging tools
    send_appointment_confirmation,
    send_appointment_reminder,

    # Day 7 payment tools
    record_payment,
    check_payment_status,

    # Day 7 calendar tools
    check_availability,
    create_appointment,
    update_appointment,
    cancel_appointment,

    # Day 7 document tools
    generate_appointment_document,
    retrieve_appointment_document,
]

# Tools requiring human approval before execution
NEEDS_APPROVAL = {
    "send_message",
    "record_payment",
    "send_appointment_confirmation",
    "send_appointment_reminder",
}