import os
from datetime import date

from dotenv import load_dotenv

load_dotenv()

from fastapi import Cookie, FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from schemas import ChatRequest
from services.booking.service import reserve_appointment, SlotTakenError
from services.booking.booking_db import available_slots
from services.booking.schemas import BookingRequest
from services.agent.agent import ask_assistant, SESSION_TTL
from services.agent.schemas import Message
from logger.logger import logger

limiter = Limiter(key_func=get_remote_address)

IS_PROD = os.getenv("ENV") == "production"
app = FastAPI(
    title="Bright Smile Clinic Concierge",
    docs_url=None if IS_PROD else "/docs",
    redoc_url=None if IS_PROD else "/redoc",
    openapi_url=None if IS_PROD else "/openapi.json",
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/bright-smile-concierge")
@limiter.limit("10/minute;200/day")
def bright_smile_concierge(
    request: Request,
    body: ChatRequest,
    response: Response,
    session_id: str | None = Cookie(default=None),
) -> Message:
    try:
        session_id, reply = ask_assistant(
            session_id, Message(role="user", content=body.message)
        )
        response.set_cookie(
            key="session_id",
            value=session_id,
            httponly=True,  # JavaScript on the page can't read it
            secure=os.getenv("COOKIE_SECURE", "false") == "true",
            samesite="lax",
            max_age=SESSION_TTL,
        )
        return reply
    except Exception:
        logger.exception("Error in /api/bright-smile-concierge endpoint")
        raise HTTPException(
            status_code=503, detail="The service is temporarily unavailable."
        )


@app.post("/api/book-appointment")
@limiter.limit("5/minute")
def book_appointment(request: Request, booking_info: BookingRequest):
    """
    Book an appointment by saving the booking information to the database and confirming the booking.

    Args:
        booking_info (BookingRequest): A pydantic model containing booking details such as:
    """
    logger.info("Booking request received")
    try:
        return reserve_appointment(booking_info, platform="email")
    except SlotTakenError:
        raise HTTPException(status_code=409, detail="That time was just taken.")


@app.get("/api/available-slots")
@limiter.limit("30/minute")
def get_available_slots(request: Request, day: date):
    """
    Gets the avaiable booking slots for the selected date.
    Returns:
        - List of dectionaries with available slots for the given date as the form {id: ID, time: Time}.
    """
    return {"slots": available_slots(day)}


@app.get("/api/services")
def get_services():
    """
    Gets the list of services offered by the clinic.
    Returns:
        - List of dictionaries with service names in English and Arabic as the form {name_en: Name, name_ar: Name}.
    """
    from config import SERVICES

    return {"services": [{"name_en": s[0], "name_ar": s[1]} for s in SERVICES]}
