from datetime import date, datetime, time, timedelta

from config import CLINIC_TZ
from db import get_connection

from logger.logger import logger


def available_slots(day: date) -> list[dict]:
    day_start = datetime.combine(day, time.min, tzinfo=CLINIC_TZ)
    day_end = day_start + timedelta(days=1)

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT s.id, s.start_time
            FROM slots s
            WHERE s.start_time >= %s
            AND s.start_time <  %s
            AND s.start_time > now()          -- hides past slots when "today" is picked
            AND NOT EXISTS (
                SELECT 1 FROM appointments a
                WHERE a.slot_id = s.id AND a.status = 'booked'
            )
            ORDER BY s.start_time
            """,
            (day_start, day_end),
        ).fetchall()

        logger.info(
            f"Available slots for {day}: {rows}"
        )  # Debugging line to check the fetched rows

    return [
        {"id": r["id"], "time": r["start_time"].astimezone(CLINIC_TZ).strftime("%H:%M")}
        for r in rows
    ]


def save_booking(booking_info: dict):
    """
    Save the booking information to the database.

    Args:
        booking_info (dict): A dictionary containing booking details such as:
            - email (str): User's email address
            - name (str): User's name
            - telegram (str): User's Telegram username or ID
            - phone (str): User's phone number
            - time (str): Booking time in user's timezone
            - date (str): Booking date in user's timezone
            - session_type (str): Type of dental operation
            - notes (str): Additional notes provided by the user
    """
    pass  # Implementation for saving booking information to the database will go here


def retrieve_booking(booking_id: str):
    # decide with what values to retrieve the booking
    # also we currently don't have a place to view booking - we need a simple page cause the idea is about AI
    pass


def retrieve_all_bookings():
    pass
