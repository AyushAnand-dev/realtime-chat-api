from datetime import datetime
from pydantic import BaseModel


class MessageCreate(BaseModel):
    content: str
    message_type: str = "text"


class MessageResponse(BaseModel):
    id: str
    room_id: str
    user_id: int
    username: str
    content: str
    message_type: str
    created_at: datetime

    class Config:
        from_attributes = True


class WebSocketMessage(BaseModel):
    type: str  # message, typing, read
    content: str | None = None
    is_typing: bool | None = None
    message_id: str | None = None
