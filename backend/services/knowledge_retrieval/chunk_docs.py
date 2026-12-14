import os
import hashlib
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import EMBEDDING_DIM, EMBEDDING_MODEL
from services.knowledge_retrieval.knowledge_db import (
    get_stored_fingerprint,
    save_file,
)
from services.knowledge_retrieval.embeddings import embed_document
from services.knowledge_retrieval.schema import Chunk, File
from logger.logger import logger

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=700,
    chunk_overlap=100,
)

PIPELINE_VERSION = f"{EMBEDDING_MODEL}|{EMBEDDING_DIM}d|recursive-700-100|doc-format-v1"


def build_file_metadata(file_path: Path) -> dict:
    """Build metadata from information known about the file."""
    return {
        "source": file_path.as_posix(),  # Forward slashes
        "file_name": file_path.name,
        "file_type": file_path.suffix.lower(),
    }


def file_fingerprint(text: str) -> str:
    return hashlib.sha256((PIPELINE_VERSION + "\n" + text).encode("utf-8")).hexdigest()


def ingest_file(file_path: Path) -> File:
    text = file_path.read_text(encoding="utf-8")
    if get_stored_fingerprint(file_path.as_posix()) == file_fingerprint(text):
        return "unchanged"  # no API calls, no DB writes
    save_file(chunk_file(file_path))  # chunk + embed, then one transaction
    return "updated"


def chunk_file(file_path: Path) -> File:
    logger.info(f"----------- Chunking File: {file_path} -----------")

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    title = file_path.stem.split("-", 1)[-1].replace("-", " ")
    file_content = file_path.read_text(encoding="utf-8")

    # Generate file fingerprint
    fingerprint = file_fingerprint(file_content)

    # Build file-level metadata
    file_metadata = build_file_metadata(file_path)

    # Split content
    docs = text_splitter.split_text(file_content)

    # Build chunk objects. Chunks inherit file-level metadata.
    chunks = [
        Chunk(
            chunk_index=index,
            content=doc,
            embedding=embed_document(doc, title),
            # Inherit file-level metadata. Any chunk specific metadata can be added here to be later joined with file metadata.
        )
        for index, doc in enumerate(docs)
    ]

    file_object = File(
        file_path=file_path.as_posix(),
        fingerprint=fingerprint,
        metadata=file_metadata,
        chunks=chunks,
    )

    logger.info(
        f"File {file_path} successfully processed. "
        f"Chunks: {len(chunks)} | Fingerprint: {fingerprint[:12]}"
    )

    return file_object


def ingest_knowledge_files(file_paths: list[Path]) -> dict:
    summary = {"updated": 0, "unchanged": 0, "failed": 0}
    for path in file_paths:
        try:
            summary[ingest_file(path)] += 1
        except Exception:
            logger.exception(f"Error processing {path}")
            summary["failed"] += 1
    return summary


# if __name__ == "__main__":
#     # result = chunk_file(Path("data/01-about-the-clinic.md"))
#     # result = ingest_knowledge_files(generate_knowledge_path_list())

#     print(result.model_dump(exclude={"chunks"}))
#     print(f"Number of chunks: {len(result.chunks)}")
