from types import SimpleNamespace

import psycopg
import pytest

from services.booking import service
from services.booking.schemas import BookingRequest
from services.booking.service import SlotTakenError, reserve_appointment


class FakeConn:
    """Stands in for a DB connection. Works in a `with` block, like the real one."""

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False  # False = don't swallow exceptions


def make_unique_violation(constraint_name):
    """A UniqueViolation that reports the constraint we choose."""

    class FakeUniqueViolation(psycopg.errors.UniqueViolation):
        @property
        def diag(self):
            return SimpleNamespace(constraint_name=constraint_name)

    return FakeUniqueViolation()


@pytest.fixture
def booking():
    return BookingRequest(
        name="Sara Ahmad",
        email="sara@example.com",
        phone="+970 59 123 4567",
        slot_id=7,
        session_type="Cleaning",
        notes="First visit",
    )


@pytest.fixture
def calls(monkeypatch):
    """Replace the DB functions inside service.py and record how they're called."""
    recorded = {"add_patient": [], "save_appointment": []}

    monkeypatch.setattr(service, "get_connection", lambda: FakeConn())
    monkeypatch.setattr(
        service,
        "add_patient",
        lambda conn, name, email, phone: recorded["add_patient"].append(
            (name, email, phone)
        ),
    )
    monkeypatch.setattr(service, "get_patient_id", lambda conn, phone: 42)
    monkeypatch.setattr(
        service,
        "save_appointment",
        lambda conn, **kwargs: recorded["save_appointment"].append(kwargs),
    )
    return recorded


def test_reserve_returns_a_booking_code(calls, booking):
    result = reserve_appointment(booking)
    assert result["code"].startswith("BS-")


def test_reserve_saves_patient_and_appointment_correctly(calls, booking):
    result = reserve_appointment(booking)

    assert calls["add_patient"] == [
        ("Sara Ahmad", "sara@example.com", "+970 59 123 4567")
    ]
    assert calls["save_appointment"] == [
        {
            "code": result["code"],  # the same code we returned to the caller
            "slot_id": 7,
            "service_name": "Cleaning",
            "patient_id": 42,  # the id our fake get_patient_id returned
            "notes": "First visit",
        }
    ]


def test_taken_slot_raises_slot_taken_error(calls, booking, monkeypatch):
    def raise_taken(conn, **kwargs):
        raise make_unique_violation("one_active_booking_per_slot")

    monkeypatch.setattr(service, "save_appointment", raise_taken)

    with pytest.raises(SlotTakenError):
        reserve_appointment(booking)


def test_other_unique_violations_are_not_hidden(calls, booking, monkeypatch):
    def raise_other(conn, **kwargs):
        raise make_unique_violation("some_other_constraint")

    monkeypatch.setattr(service, "save_appointment", raise_other)

    with pytest.raises(psycopg.errors.UniqueViolation):
        reserve_appointment(booking)
