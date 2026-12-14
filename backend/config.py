from zoneinfo import ZoneInfo
from pathlib import Path

# ----------------------------------------------------------------------
# General configuration
# ----------------------------------------------------------------------

MAX_HISTORY_MESSAGES = 20  # keep this even
MAX_SESSIONS = 1000
API_TIMEOUT_SECONDS = 30

# ----------------------------------------------------------------------
# Booking Service
# ----------------------------------------------------------------------

CLINIC_TZ = ZoneInfo("Asia/Hebron")  # the clinic's local timezone
OPEN_HOUR = 9  # first slot starts at 09:00
CLOSE_HOUR = 17  # last slot ends at 17:00
SLOT_MINUTES = 30  # length of one slot
DAYS_AHEAD = 30  # create slots for the next 30 days
CLOSED_WEEKDAYS = {4}  # Monday=0 ... Friday=4 ... Sunday=6

SERVICES = [
    ("Check-up & cleaning", "فحص وتنظيف"),
    ("Teeth whitening", "تبييض الأسنان"),
    ("Dental implant consultation", "استشارة زراعة أسنان"),
    ("Filling", "حشوة"),
    ("Root canal", "علاج عصب"),
    ("Braces consultation", "استشارة تقويم"),
]

CONFIRMATION_EMAIL_TEMPLATE = """
<html>
<head>
    <style>
        body {
            font-family: Arial, sans-serif;
            background-color: #f4f4f4;
            margin: 0;
            padding: 0;
        }
        .container {
            max-width: 600px;
            margin: 20px auto;
            background-color: #ffffff;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
        }
        h1 {
            color: #333333;
        }
        p {
            color: #555555;
        }
        .footer {
            margin-top: 20px;
            font-size: 12px;
            color: #999999;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Booking Confirmation</h1>
        <p>Dear {name},</p>
        <p>Thank you for booking an appointment with Bright Smile Dental Center. Here are your booking details:</p>
        <ul>
            <li><strong>Date:</strong> {date}</li>
            <li><strong>Time:</strong> {time}</li>
            <li><strong>Session Type:</strong> {session_type}</li>
            <li><strong>Notes:</strong> {notes}</li>
        </ul>
        <p>Please make sure to arrive on time and bring any necessary documents.</p>
        <p>We look forward to seeing you!</p>
        <div class="footer">
            <p>Bright Smile Dental Center</p>
            <p>123 Smile Street, Happy Town, HT 12345</p>
            <p>Email: info@brightsmile.com</p>
        </div>
    </div>
</body>
</html>
"""


# ----------------------------------------------------------------------
# Ingestion pipeline
# ----------------------------------------------------------------------

knowledge_files = [
    "01-about-the-clinic.md",
    "02-services.md",
    "03-treatments-explained.md",
    "04-booking-cancellations-refunds.md",
    "05-insurance-and-payments.md",
    "06-medical-history-and-safety.md",
    "07-aftercare.md",
    "08-children-and-teenagers.md",
    "09-visiting-the-clinic.md",
    "10-faq.md",
]


def generate_knowledge_path_list() -> list[Path]:
    """
    Generate a list of Path objects for the knowledge files.

    Args:
        knowledge_files (list[str]): A list of knowledge file names.

    Returns:
        list[Path]: A list of Path objects for the knowledge files.
    """
    return [Path("data") / filename for filename in knowledge_files]


# ----------------------------------------------------------------------
# Embedding configuration
# ----------------------------------------------------------------------

EMBEDDING_DIM = 768
EMBEDDING_MODEL = "gemini-embedding-2"


# ----------------------------------------------------------------------
# Assitant configuration
# ----------------------------------------------------------------------

MAX_OUTPUT_TOKENS = 1024
MAX_TOOL_ROUNDS = 5
FALLBACK_TEXT = "Sorry, I couldn't complete that. Please try again or call the clinic."
