from typing import Any
from pydantic import BaseModel, Field


class Chunk(BaseModel):
    chunk_index: int
    metadata: dict[str, Any] = Field(default_factory=dict)
    content: str
    embedding: list[float] | None = None


class File(BaseModel):
    file_path: str
    fingerprint: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    chunks: list[Chunk] = Field(default_factory=list)
