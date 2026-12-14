import json
from pathlib import Path
from psycopg.types.json import Jsonb

from config import EMBEDDING_DIM
from db import get_connection
from logger.logger import logger

UPSERT_FILE = """
INSERT INTO files (file_path, fingerprint, metadata)
VALUES (%s, %s, %s)
ON CONFLICT (file_path) DO UPDATE
SET fingerprint = EXCLUDED.fingerprint,
    metadata    = EXCLUDED.metadata,
    updated_at  = now()
RETURNING id
"""

INSERT_CHUNK = """
INSERT INTO chunks (file_id, chunk_index, content, embedding)
VALUES (%s, %s, %s, %s::vector)
"""


def get_stored_fingerprint(file_path: str) -> str | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT fingerprint FROM files WHERE file_path = %s", (file_path,)
        ).fetchone()
    return row["fingerprint"] if row else None


def save_file(file) -> None:
    """Insert or replace one file and all its chunks. All or nothing."""
    for c in file.chunks:
        if len(c.embedding) != EMBEDDING_DIM:
            raise ValueError(
                f"{file.file_path} chunk {c.chunk_index}: expected "
                f"{EMBEDDING_DIM} dimensions, got {len(c.embedding)}"
            )

    with get_connection() as conn:
        with conn.transaction():  # commits at the end, rolls back on any error
            file_id = conn.execute(
                UPSERT_FILE,
                (file.file_path, file.fingerprint, Jsonb(file.metadata)),
            ).fetchone()["id"]

            conn.execute("DELETE FROM chunks WHERE file_id = %s", (file_id,))

            with conn.cursor() as cur:
                cur.executemany(
                    INSERT_CHUNK,
                    [
                        (file_id, c.chunk_index, c.content, json.dumps(c.embedding))
                        for c in file.chunks
                    ],
                )
    logger.info(f"Saved {file.file_path}: {len(file.chunks)} chunks")


def delete_missing_files(existing_paths: list[str]) -> int:
    """Remove files (and their chunks) that no longer exist on disk."""
    if not existing_paths:  # never wipe everything because a folder was empty
        return 0
    with get_connection() as conn:
        with conn.transaction():
            rows = conn.execute(
                "DELETE FROM files WHERE file_path <> ALL(%s) RETURNING file_path",
                (existing_paths,),
            ).fetchall()
    return len(rows)


def init_knowledge_schema() -> None:
    sql = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
    logger.info("Initializing knowledge schema...")
    logger.debug(f'Knowledge schema SQL path: {Path(__file__).parent / "schema.sql"}')

    with get_connection() as conn:
        with conn.transaction():
            conn.execute(sql)


if __name__ == "__main__":
    init_knowledge_schema()
