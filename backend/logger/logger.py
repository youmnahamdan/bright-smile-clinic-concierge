import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOGS_DIR = Path(Path(__file__).parent / "logs")
FILE_NAME = "app.log"

LOGS_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE_PATH = LOGS_DIR / FILE_NAME

# 1. Create the logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Prevent duplicate logs if this module is imported multiple times
if not logger.handlers:
    # 2. Configure the circular file handler
    # maxBytes=5*1024*1024 -> 5 MB per file
    # backupCount=3        -> Keeps app.log plus 3 backups (app.log.1, app.log.2, app.log.3)
    circular_handler = RotatingFileHandler(
        filename=LOG_FILE_PATH,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )

    # 3. Optional: Also print logs to the console
    console_handler = logging.StreamHandler()

    # 4. Set the log message format
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    circular_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # 5. Attach handlers to the logger
    logger.addHandler(circular_handler)
    # logger.addHandler(console_handler)
