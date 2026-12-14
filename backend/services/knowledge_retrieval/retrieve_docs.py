# call db funciton to retrieve chunks based on user query
# how does rag retrieval work? - hyprid search - vector search + keyword search
# use embeddings to transform the ruery into vectors for the search.


# claude says that there is something with my code that i need to change.


import json

from db import get_connection
from services.knowledge_retrieval.embeddings import embed_query
from logger.logger import logger

SQL_SEARCH = """
SELECT c.id, f.file_path, c.chunk_index, c.content, c.embedding <=> %s::vector AS distance
FROM chunks c 
JOIN files f on f.id = c.file_id
ORDER BY distance
LIMIT %s
"""


def search_chunks(query: str, k: int = 5) -> list[dict]:
    rows = None
    vector = json.dumps(embed_query(query))
    with get_connection() as conn:
        rows = conn.execute(SQL_SEARCH, (vector, k))
    return [dict(r) for r in rows]


if __name__ == "__main__":
    questions = [
        "what is a root canal procedure?",
        "are you covered by my insurance?",
        "I had heart surgery and react badly to some medications",
        "my tooth hurts after the filling, is this normal?",
        "do you accept cryptocurrency payments?",
    ]
    for q in questions:
        print(f"\n{q}")
        for r in search_chunks(q, k=3):
            name = r["file_path"].split("/")[-1]
            preview = r["content"][:70].replace("\n", " ")
            print(f"  {r['distance']:.3f}  {name:<36} {preview}")
