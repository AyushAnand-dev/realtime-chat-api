from datetime import datetime
from pydantic import BaseModel, Field


class RoomCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = None
    is_private: bool = False


class RoomResponse(BaseModel):
    id: str
    name: str
    description: str | None
    created_by: int
    created_at: datetime
    is_private: bool
    member_count: int = 0

    class Config:
        from_attributes = True
