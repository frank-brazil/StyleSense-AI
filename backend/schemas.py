from pydantic import BaseModel, Field, field_validator

class ChatInput(BaseModel):
    message: str = Field(max_length=500)

    @field_validator("message")
    @classmethod
    def clean(cls, value):
        value = " ".join(value.split())
        if not value or any(ord(c) < 32 for c in value):
            raise ValueError("Enter a message.")
        return value
