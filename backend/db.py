import os
import sys
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()

def get_connection() -> psycopg.Connection:
    """Open a connection to Neon using the DB_CONNECTION_STRING secret."""
    url = os.getenv("DB_CONNECTION_STRING")
    if not url:
        sys.exit("DB_CONNECTION_STRING is missing. Put it in booking_service/.env")
    return psycopg.connect(
        url,
        row_factory=dict_row,   # rows behave like dicts: row["name_en"]
        connect_timeout=30,     # Neon may be asleep; the first connection can be slow
    )

