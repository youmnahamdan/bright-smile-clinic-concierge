import os
from google import genai
from google.genai import types

from config import EMBEDDING_DIM, EMBEDDING_MODEL

_client = None


def get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=os.getenv("API"))
    return _client


def _embed(text: str) -> list[float]:

    result = get_client().models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(output_dimensionality=EMBEDDING_DIM),
    )
    return result.embeddings[0].values


def embed_document(content: str, title: str | None = None) -> list[float]:
    return _embed(f"title: {title or 'none'} | text: {content}")


def embed_query(query: str) -> list[float]:
    return _embed(f"task: search result | query: {query}")
