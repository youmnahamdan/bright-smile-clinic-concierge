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


def add_patient(conn, name: str, email: str | None, phone: str) -> None:
    conn.execute(
        """
        INSERT INTO patients (name, email, phone)
        VALUES (%s, %s, %s)
        ON CONFLICT (phone) DO NOTHING
        """,
        (name, email, phone),
    )


def get_patient_id(conn, phone: str) -> int:
    row = conn.execute("SELECT id FROM patients WHERE phone = %s", (phone,)).fetchone()
    return row["id"]


def save_appointment(
    conn, *, code: str, slot_id: int, service_name: str, patient_id: int, notes: str
) -> None:
    conn.execute(
        """
        INSERT INTO appointments (code, slot_id, service_id, patient_id, notes)
        VALUES (%s, %s, (SELECT id FROM services WHERE name_en = %s), %s, %s)
        """,
        (code, slot_id, service_name, patient_id, notes),
    )
