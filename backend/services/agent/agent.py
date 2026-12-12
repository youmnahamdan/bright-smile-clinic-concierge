import os
import uuid
import time
from pathlib import Path

from anthropic import Anthropic

from config import MAX_OUTPUT_TOKENS, MAX_TOOL_ROUNDS, FALLBACK_TEXT
from services.agent.schemas import Message
from services.agent.tools import TOOL_HANDLERS, TOOLS

from logger.logger import logger

_client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

_sessions: dict[str, dict] = {}  # id -> {"messages":[], "last_used"}
SESSION_TTL = 30 * 60

SYSTEM_PROMPT = (Path(__file__).parent / "system_prompt.md").read_text()


def get_session(session_id: str | None) -> tuple[str, list]:
    now = time.time()
    # drop idle sessions
    for sid in [s for s, v in _sessions.items() if now - v["last_used"] > SESSION_TTL]:
        del _sessions[sid]
    # unknown or missing ID -> brand new session
    if session_id not in _sessions:
        session_id = str(uuid.uuid4())
        _sessions[session_id] = {"messages": [], "last_used": now}
    _sessions[session_id]["last_used"] = now
    return session_id, _sessions[session_id]["messages"]


def extract_text(response) -> str:
    return "".join(b.text for b in response.content if b.type == "text")


def invoke_anthropic_messages(messages, tools=[]):
    logger.debug("System Prompt was loaded" if SYSTEM_PROMPT else "No System Prompt")
    response = _client.messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"),
        max_tokens=MAX_OUTPUT_TOKENS,
        system=SYSTEM_PROMPT,
        messages=messages,
        tools=tools,
    )
    return response


def run_tool(block) -> dict:
    try:
        logger.debug("TOOL CALL DETAILS")
        logger.debug(f"NAME: {block.name} INPUTS: {block.input}")

        result = TOOL_HANDLERS[block.name](**block.input)
        return {
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": "\n".join(result),
        }
    except Exception as e:
        logger.exception(
            f"Tool call failed. Tool details: {block.name} {block.input}. Exception: {e}"
        )
        return {
            "type": "tool_result",
            "tool_use_id": block.id,
            "content": "Tool call failed. Don't make guesses and tell the user to call the clinic cause you can't find the data",
            "is_error": True,
        }


def ask_assistant(session_id: str | None, message: Message) -> tuple[str, Message]:
    """
    Send a message to the assistant and get a response.

    Args:
        session_id: conversation session id
        message (Message): The message to send to the assistant.

    Returns:
        Message: The assistant's response message.
        str: session ID
    """
    session_id, messages = get_session(session_id)
    messages.append({"role": message.role, "content": message.content})

    for _ in range(MAX_TOOL_ROUNDS):
        response = invoke_anthropic_messages(messages, TOOLS)
        logger.debug(f"Raw assistant response: {response}")

        # stop_reason can be "tool_use" or "end_turn"
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})

            messages.append(
                {
                    "role": "user",
                    "content": [
                        run_tool(block)
                        for block in response.content
                        if block.type == "tool_use"
                    ],
                }
            )
            continue

        if response.stop_reason != "end_turn":
            logger.warning(f"Unexpected stop reason by claude: {response.stop_reason}")

        text = extract_text(response)
        if text:
            messages.append({"role": "assistant", "content": text})
            return session_id, Message(role="assistant", content=text)
        break

    return session_id, Message(role="assistant", content=FALLBACK_TEXT)


if __name__ == "__main__":
    session_id = None
    print("---Bright Smile Concierge---")
    while True:
        user_query = input("ask assistant >>  ")
        if user_query:
            session_id, reply = ask_assistant(
                session_id, Message(role="user", content=user_query)
            )
            print(f"Assistant >>  {reply.content}")
