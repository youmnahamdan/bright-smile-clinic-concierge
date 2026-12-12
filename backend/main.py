import os

from datetime import date
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Cookie, Response
from fastapi.middleware.cors import CORSMiddleware

from schemas import ChatRequest
from services.booking.service import reserve_appointment
from services.booking.booking_db import available_slots
from services.booking.schemas import BookingRequest
from services.agent.agent import ask_assistant, SESSION_TTL
from services.agent.schemas import Message
from logger.logger import logger

load_dotenv()

app = FastAPI(
    title="Bright Smile Clinic Concierge",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/bright-smile-concierge")
def bright_smile_concierge(
    body: ChatRequest, response: Response, session_id: str | None = Cookie(default=None)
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
def book_appointment(booking_info: BookingRequest):
    """
    Book an appointment by saving the booking information to the database and confirming the booking.

    Args:
        booking_info (BookingRequest): A pydantic model containing booking details such as:
    """
    # book_appointment(booking_info, platform)
    logger.info(f"Booking info received.")

    status = reserve_appointment(booking_info, platform="email")
    return {"status": status}


@app.get("/api/available-slots")
def get_available_slots(day: date):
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


# @app.post("/api/ingest-files")
# def ingestion_pipeline():
#     try:

#         ingestion_summary = ingest_knowledge_files(generate_knowledge_path_list())
#         logger.debug(f"Ingestion Summary: {ingestion_summary}")
#         return ingestion_summary
#     except Exception as e:
#         logger.error(f"Error in /api/ingest-files endpoint: {str(e)}")
#         raise HTTPException(
#             status_code=503,
#             detail=f"The demo service is temporarily unavailable. {str(e)}",
#         )
