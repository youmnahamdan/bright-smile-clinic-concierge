import os

from datetime import date
import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from anthropic import Anthropic

from services.booking.service import reserve_appointment
from services.booking.booking_db import available_slots
from services.booking.schemas import BookingRequest

from logger.logger import logger

load_dotenv()

app = FastAPI(
    title="Bright Smile Clinic Concierge",
    telemetry={"tracing": False, "metrics": False, "logs": False},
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


@app.post("/api/hello")
def hello():
    try:
        with psycopg.connect(os.environ["DB_CONNECTION_STRING"]) as connection:
            connection.execute("SELECT 1")

        client = Anthropic()
        response = client.messages.create(
            model=os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"),
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": "Reply with a short friendly greeting for Bright Smile Dental Center.",
                }
            ],
        )

        output_text = response.content[0].text

        logger.info(f"Claude's Response: {output_text}")
        logger.info(f"Claude's Response Object: {response}")

        return {
            "database": "connected",
            "message": output_text,
        }

    except Exception as e:
        logger.error(f"Error in /api/hello endpoint: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail=f"The demo service is temporarily unavailable. {str(e)}",
        )


@app.post("/api/bright-smile-concierge")
def bright_smile_concierge():
    try:
        # call the assistant function here
        # remove the hello endpoint
        pass
    except Exception as e:
        logger.error(f"Error in /api/bright-smile-concierge endpoint: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail=f"The demo service is temporarily unavailable. {str(e)}",
        )


@app.post("/api/book-appointment")
def book_appointment(booking_info: BookingRequest):
    """
    Book an appointment by saving the booking information to the database and confirming the booking.

    Args:
        booking_info (BookingRequest): A pydantic model containing booking details such as:
    """
    # book_appointment(booking_info, platform)
    logger.info(f"Type of booking info received: {type(booking_info)}")
    logger.info(f"Booking info received: {booking_info}")

    status = reserve_appointment(booking_info, platform="email")
    return {"status": status}


@app.get("/api/available-slots")
def get_available_slots(date: date):
    """
    Gets the avaiable booking slots for the selected date.
    Returns:
        - List of dectionaries with available slots for the given date as the form {id: ID, time: Time}.
    """
    return {"slots": available_slots(date)}


@app.get("/api/services")
def get_services():
    """
    Gets the list of services offered by the clinic.
    Returns:
        - List of dictionaries with service names in English and Arabic as the form {name_en: Name, name_ar: Name}.
    """
    from config import SERVICES

    return {"services": [{"name_en": s[0], "name_ar": s[1]} for s in SERVICES]}
