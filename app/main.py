from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import redis.asyncio as redis

from app.config import get_settings
from app.core.database import engine, Base
from app.core.connection_manager import ConnectionManager
from app.api.routes import auth, rooms, websocket

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    app.state.redis = redis.from_url(settings.redis_url, decode_responses=True)
    app.state.manager = ConnectionManager(app.state.redis)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown
    await app.state.redis.close()


app = FastAPI(
    title="Real-time Chat API",
    description="WebSocket-based chat with Redis Pub/Sub",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(rooms.router, prefix="/api/v1/rooms", tags=["Rooms"])
app.include_router(websocket.router, tags=["WebSocket"])


@app.get("/")
async def root():
    return {"name": "Real-time Chat API", "version": "1.0.0", "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
