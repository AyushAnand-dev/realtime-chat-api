from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.room import Room, RoomMember
from app.models.message import Message
from app.models.user import User
from app.schemas.room import RoomCreate, RoomResponse
from app.schemas.message import MessageResponse

router = APIRouter()


async def get_current_user_id(token: str = None) -> int:
    # Simplified - in production, decode JWT
    return 1


@router.post("", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
async def create_room(
    room_data: RoomCreate,
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    room = Room(
        name=room_data.name,
        description=room_data.description,
        created_by=user_id,
        is_private=1 if room_data.is_private else 0,
    )
    db.add(room)
    await db.commit()
    await db.refresh(room)

    # Add creator as admin
    member = RoomMember(room_id=room.id, user_id=user_id, role="admin")
    db.add(member)
    await db.commit()

    return RoomResponse(
        id=room.id,
        name=room.name,
        description=room.description,
        created_by=room.created_by,
        created_at=room.created_at,
        is_private=bool(room.is_private),
        member_count=1,
    )


@router.get("", response_model=list[RoomResponse])
async def list_rooms(
    db: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    result = await db.execute(
        select(Room)
        .join(RoomMember)
        .where(RoomMember.user_id == user_id)
        .options(selectinload(Room.members))
    )
    rooms = result.scalars().all()

    return [
        RoomResponse(
            id=room.id,
            name=room.name,
            description=room.description,
            created_by=room.created_by,
            created_at=room.created_at,
            is_private=bool(room.is_private),
            member_count=len(room.members),
        )
        for room in rooms
    ]


@router.get("/{room_id}/messages", response_model=list[MessageResponse])
async def get_messages(
    room_id: str,
    db: AsyncSession = Depends(get_db),
    limit: int = 50,
    offset: int = 0,
):
    result = await db.execute(
        select(Message)
        .where(Message.room_id == room_id)
        .options(selectinload(Message.user))
        .order_by(Message.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    messages = result.scalars().all()

    return [
        MessageResponse(
            id=msg.id,
            room_id=msg.room_id,
            user_id=msg.user_id,
            username=msg.user.username,
            content=msg.content,
            message_type=msg.message_type,
            created_at=msg.created_at,
        )
        for msg in reversed(messages)
    ]
