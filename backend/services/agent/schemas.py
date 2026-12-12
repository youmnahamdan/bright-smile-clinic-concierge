from pydantic import BaseModel, Field


class Message(BaseModel):
    role: str = Field(
        ..., description="The role of the message sender (e.g., 'user', 'assistant')."
    )
    content: str = Field(..., description="The content of the message.")
