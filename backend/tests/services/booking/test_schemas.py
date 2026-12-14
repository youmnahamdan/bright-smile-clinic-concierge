import pytest
from pydantic import ValidationError

from services.booking.schemas import BookingRequest

# One known-good booking. Every test starts from this and changes ONE thing,
# so when a test fails you know exactly which field caused it.
VALID = {
    "name": "Sara Ahmad",
    "email": "sara@example.com",
    "phone": "+970 59 123 4567",
    "slot_id": 1,
    "session_type": "Cleaning",
}


def make(**overrides):
    """Build a BookingRequest from VALID, replacing only the given fields."""
    return BookingRequest(**{**VALID, **overrides})


def test_valid_booking_is_accepted():
    req = make()
    assert req.name == "Sara Ahmad"
    assert req.notes == ""  # the default kicks in when notes is omitted


@pytest.mark.parametrize("field", ["name", "email", "phone", "slot_id", "session_type"])
def test_required_fields_are_enforced(field):
    data = {k: v for k, v in VALID.items() if k != field}
    with pytest.raises(ValidationError):
        BookingRequest(**data)


@pytest.mark.parametrize(
    "field, value",
    [
        ("name", "A"),  # 1 char, min is 2
        ("name", "x" * 101),  # max is 100
        ("email", "not-an-email"),
        ("phone", "123456"),  # 6 chars, min is 7
        ("phone", "1" * 21),  # max is 20
        ("phone", "555-abc-1234"),  # letters fail the regex
        ("slot_id", "abc"),
        ("session_type", ""),
        ("notes", "x" * 501),  # max is 500
    ],
)
def test_invalid_values_are_rejected(field, value):
    with pytest.raises(ValidationError):
        make(**{field: value})


@pytest.mark.parametrize(
    "field, value",
    [
        ("name", "Al"),  # exactly the minimum
        ("name", "x" * 100),  # exactly the maximum
        ("phone", "1234567"),
        ("phone", "1" * 20),
        ("notes", "x" * 500),
    ],
)
def test_boundary_values_are_accepted(field, value):
    make(**{field: value})  # passing = no exception raised
