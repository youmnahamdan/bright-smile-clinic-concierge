from services.knowledge_retrieval.retrieve_docs import search_chunks

# Tool definition
SEARCH_KNOWLEDGE = {
    "name": "search_knowledge",
    "description": (
        "Search the clinic's knowledge base for information about services, "
        "treatments, pricing, insurance, aftercare, opening hours, and policies. "
        "Use this whenever the patient asks a question about the clinic. "
        "Do not use it for making or changing bookings."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "User's query about the clinic and its services.",
            }
        },
        "required": ["query"],
    },
}


# Pass to agent
TOOLS = [SEARCH_KNOWLEDGE]


def run_search_knowledge(query: str) -> list[str]:
    retrieved_chunks = search_chunks(query, k=4)
    return [
        f"File: {chunk["file_path"]}\nChunk Index: {chunk["chunk_index"]}\nContent: {chunk["content"]}"
        for chunk in retrieved_chunks
    ]


TOOL_HANDLERS = {"search_knowledge": run_search_knowledge}
