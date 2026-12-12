import os
from google import genai
from google.genai import types

from config import EMBEDDING_DIM, EMBEDDING_MODEL

_client = genai.Client(api_key=os.getenv("API"))


def _embed(text: str) -> list[float]:
    result = _client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(output_dimensionality=EMBEDDING_DIM),
    )
    return result.embeddings[0].values


def embed_document(content: str, title: str | None = None) -> list[float]:
    return _embed(f"title: {title or 'none'} | text: {content}")


def embed_query(query: str) -> list[float]:
    return _embed(f"task: search result | query: {query}")
