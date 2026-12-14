from pathlib import Path
from datetime import datetime, time, timedelta

import psycopg

from db import get_connection
from config import (
    SERVICES,
    CLINIC_TZ,
    DAYS_AHEAD,
    CLOSED_WEEKDAYS,
    OPEN_HOUR,
    CLOSE_HOUR,
    SLOT_MINUTES,
)

SCHEMA = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")


def seed_services(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO services (name_en, name_ar) VALUES (%s, %s) "
            "ON CONFLICT (name_en) DO NOTHING",
            SERVICES,
        )


def seed_slots(conn: psycopg.Connection) -> None:
    """Create slots for the next DAYS_AHEAD days, skipping closed weekdays."""
    today = datetime.now(CLINIC_TZ).date()
    rows = []
    for offset in range(1, DAYS_AHEAD + 1):  # start tomorrow, not today
        day = today + timedelta(days=offset)
        if day.weekday() in CLOSED_WEEKDAYS:
            continue
        current = datetime.combine(day, time(OPEN_HOUR, 0), tzinfo=CLINIC_TZ)
        end = datetime.combine(day, time(CLOSE_HOUR, 0), tzinfo=CLINIC_TZ)
        while current < end:
            rows.append((current,))
            current += timedelta(minutes=SLOT_MINUTES)
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO slots (start_time) VALUES (%s) "
            "ON CONFLICT (start_time) DO NOTHING",
            rows,
        )


def init_db(reset: bool = False) -> None:
    """Build the database. Safe to run more than once.

    Everything runs in ONE transaction: if any step fails, nothing is saved.
    The `with` block commits on success, rolls back on error, and closes.
    """
    with get_connection() as conn:
        if reset:
            conn.execute(
                "DROP TABLE IF EXISTS appointments, slots, services, patients CASCADE"
            )
        conn.execute(SCHEMA)  # create tables + indexes
        seed_services(conn)
        seed_slots(conn)


def print_summary() -> None:
    with get_connection() as conn:
        for table in ("services", "slots", "appointments"):
            row = conn.execute(f"SELECT COUNT(*) AS n FROM {table}").fetchone()
            print(f"{table:<13} {row['n']} rows")


if __name__ == "__main__":
    init_db(reset=True)
    print_summary()
