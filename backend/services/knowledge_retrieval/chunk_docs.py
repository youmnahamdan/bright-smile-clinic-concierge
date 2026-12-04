import hashlib
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from services.knowledge_retrieval.schema import Chunk, File
from logger.logger import logger

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=700,
    chunk_overlap=100,
)


def build_file_metadata(file_path: Path) -> dict:
    """Build metadata from information known about the file."""
    return {
        "source": file_path.as_posix(),  # Forward slashes
        "file_name": file_path.name,
        "file_type": file_path.suffix.lower(),
    }


def chunk_file(file_path: Path) -> File:
    logger.info(f"----------- Chunking File: {file_path} -----------")

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    file_content = file_path.read_text(encoding="utf-8")

    # Generate file fingerprint
    fingerprint = hashlib.sha256(file_content.encode("utf-8")).hexdigest()

    # Build file-level metadata
    file_metadata = build_file_metadata(file_path)

    # Split content
    docs = text_splitter.split_text(file_content)

    # Build chunk objects. Chunks inherit file-level metadata.
    chunks = [
        Chunk(
            chunk_index=index,
            content=doc,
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


if __name__ == "__main__":
    result = chunk_file(Path("data/01-about-the-clinic.md"))

    print(result.model_dump(exclude={"chunks"}))
    print(f"Number of chunks: {len(result.chunks)}")
