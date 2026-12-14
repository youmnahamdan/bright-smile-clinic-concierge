from pydantic import BaseModel, EmailStr, Field


class BookingRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr | None = None
    phone: str = Field(min_length=7, max_length=20, pattern=r"^[+\d\s()-]+$")
    slot_id: int
    session_type: str = Field(min_length=1, max_length=100)
    notes: str = Field(default="", max_length=500)
