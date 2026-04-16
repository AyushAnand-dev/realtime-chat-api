import json
import asyncio
from typing import Dict, Set
from fastapi import WebSocket
from datetime import datetime


class ConnectionManager:
    """Manages WebSocket connections with Redis Pub/Sub for scaling."""

    def __init__(self, redis_client):
        self.redis = redis_client
        self.active_connections: Dict[str, Set[WebSocket]] = {}  # room_id -> connections
        self.user_connections: Dict[str, WebSocket] = {}  # user_id -> connection
        self._pubsub_tasks: Dict[str, asyncio.Task] = {}

    async def connect(self, websocket: WebSocket, room_id: str, user_id: str, username: str):
        """Connect a user to a room."""
        await websocket.accept()

        if room_id not in self.active_connections:
            self.active_connections[room_id] = set()
            # Start listening to Redis channel for this room
            self._pubsub_tasks[room_id] = asyncio.create_task(
                self._listen_to_channel(room_id)
            )

        self.active_connections[room_id].add(websocket)
        self.user_connections[user_id] = websocket

        # Store user presence in Redis
        await self.redis.sadd(f"room:{room_id}:users", username)
        await self.redis.set(f"user:{user_id}:online", "1", ex=3600)

        # Notify others in room
        await self.publish(room_id, {
            "type": "user_joined",
            "user": username,
            "timestamp": datetime.utcnow().isoformat()
        })

    async def disconnect(self, websocket: WebSocket, room_id: str, user_id: str, username: str):
        """Disconnect a user from a room."""
        if room_id in self.active_connections:
            self.active_connections[room_id].discard(websocket)

            if not self.active_connections[room_id]:
                del self.active_connections[room_id]
                # Cancel pubsub task
                if room_id in self._pubsub_tasks:
                    self._pubsub_tasks[room_id].cancel()
                    del self._pubsub_tasks[room_id]

        self.user_connections.pop(user_id, None)

        # Update Redis
        await self.redis.srem(f"room:{room_id}:users", username)
        await self.redis.delete(f"user:{user_id}:online")

        # Notify others
        await self.publish(room_id, {
            "type": "user_left",
            "user": username,
            "timestamp": datetime.utcnow().isoformat()
        })

    async def publish(self, room_id: str, message: dict):
        """Publish message to Redis channel."""
        await self.redis.publish(f"chat:{room_id}", json.dumps(message))

    async def _listen_to_channel(self, room_id: str):
        """Listen to Redis Pub/Sub channel and broadcast to local connections."""
        pubsub = self.redis.pubsub()
        await pubsub.subscribe(f"chat:{room_id}")

        try:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    data = message["data"]
                    await self._broadcast_local(room_id, data)
        except asyncio.CancelledError:
            await pubsub.unsubscribe(f"chat:{room_id}")
            await pubsub.close()

    async def _broadcast_local(self, room_id: str, message: str):
        """Broadcast to all local connections in a room."""
        if room_id not in self.active_connections:
            return

        dead_connections = set()
        for connection in self.active_connections[room_id]:
            try:
                await connection.send_text(message)
            except Exception:
                dead_connections.add(connection)

        # Clean up dead connections
        self.active_connections[room_id] -= dead_connections

    async def get_online_users(self, room_id: str) -> list:
        """Get list of online users in a room."""
        users = await self.redis.smembers(f"room:{room_id}:users")
        return list(users)
