"""A deliberately lazy system, so the eval runner works today.

It hands every question to a human. Replace it with your real system by writing a
function with the same shape and passing --system your_module:your_function.
"""


def ask(question: str, history: list[dict]) -> dict:
    return {
        "status": "hand_off",  # one of: answer, clarify, refuse, hand_off
        "answer": "I'm not sure about that, let me connect you with our team.",
        "retrieved_ids": [],   # ids of the chunks your retriever returned, best first
    }
