import os
import threading
import uuid
import time
from pathlib import Path

import anthropic
from anthropic import Anthropic
from langsmith.wrappers import wrap_anthropic

from config import (
    MAX_OUTPUT_TOKENS,
    MAX_TOOL_ROUNDS,
    FALLBACK_TEXT,
    MAX_HISTORY_MESSAGES,
    MAX_SESSIONS,
    API_TIMEOUT_SECONDS,
)
from services.agent.schemas import Message
from services.agent.tools import TOOL_HANDLERS, TOOLS

from logger.logger import logger

_client = None


def get_client():
    global _client
    if _client is None:
        _client = wrap_anthropic(
            Anthropic(
                api_key=os.environ.get("ANTHROPIC_API_KEY"),
                max_retries=2,
                timeout=API_TIMEOUT_SECONDS,
            )
        )

    return _client


_lock = threading.Lock()

_sessions: dict[str, dict] = {}  # id -> {"messages":[], "last_used"}
SESSION_TTL = 30 * 60

SYSTEM_PROMPT = (Path(__file__).parent / "system_prompt.md").read_text()


def get_session(session_id: str | None) -> tuple[str, list]:
    now = time.time()
    with _lock:
        for sid in [
            s for s, v in _sessions.items() if now - v["last_used"] > SESSION_TTL
        ]:
            del _sessions[sid]
        if session_id not in _sessions:
            if (
                len(_sessions) >= MAX_SESSIONS
            ):  # evict the oldest instead of growing forever
                del _sessions[min(_sessions, key=lambda s: _sessions[s]["last_used"])]
            session_id = str(uuid.uuid4())
            _sessions[session_id] = {"messages": [], "last_used": now}
        _sessions[session_id]["last_used"] = now
        return session_id, _sessions[session_id]["messages"]


def extract_text(response) -> str:
    return "".join(b.text for b in response.content if b.type == "text")


def invoke_anthropic_messages(messages, tools=[]):
    logger.debug("System Prompt was loaded" if SYSTEM_PROMPT else "No System Prompt")

    response = get_client().messages.create(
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
    session_id, history = get_session(session_id)
    user_turn = {"role": "user", "content": message.content}
    working = history + [user_turn]  # scratch copy for this turn only

    try:
        for _ in range(MAX_TOOL_ROUNDS):
            response = invoke_anthropic_messages(working, TOOLS)
            logger.debug(f"Raw assistant response: {response}")

            if response.stop_reason == "tool_use":
                working.append({"role": "assistant", "content": response.content})
                working.append(
                    {
                        "role": "user",
                        "content": [
                            run_tool(b)
                            for b in response.content
                            if b.type == "tool_use"
                        ],
                    }
                )
                continue

            if response.stop_reason != "end_turn":
                logger.warning(
                    f"Unexpected stop reason by claude: {response.stop_reason}"
                )

            text = extract_text(response)
            if text:
                # commit only now, and only the plain text of the turn
                history.extend([user_turn, {"role": "assistant", "content": text}])
                del history[:-MAX_HISTORY_MESSAGES]
                return session_id, Message(role="assistant", content=text)
            break
    except anthropic.APIError:
        logger.exception("Anthropic API call failed")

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
