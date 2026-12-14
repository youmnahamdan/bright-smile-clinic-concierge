import secrets
import psycopg

from db import get_connection
from services.booking.schemas import BookingRequest
from services.booking.booking_db import add_patient, get_patient_id, save_appointment
from config import CONFIRMATION_EMAIL_TEMPLATE

# No Is and 1s or Os and 0s
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def generate_booking_code(length: int = 6) -> str:
    return "BS-" + "".join(secrets.choice(CODE_ALPHABET) for _ in range(length))


class SlotTakenError(Exception):
    """Raised when the chosen slot already has an active booking."""


def reserve_appointment(booking_info, platform="email"):
    code = generate_booking_code()

    try:
        with get_connection() as conn:
            add_patient(
                conn, booking_info.name, booking_info.email or None, booking_info.phone
            )
            patient_id = get_patient_id(conn, booking_info.phone)
            save_appointment(
                conn,
                code=code,
                slot_id=booking_info.slot_id,
                service_name=booking_info.session_type,
                patient_id=patient_id,
                notes=booking_info.notes,
            )
    except psycopg.errors.UniqueViolation as e:
        if e.diag.constraint_name == "one_active_booking_per_slot":
            raise SlotTakenError from e
        raise

    return {"code": code}
