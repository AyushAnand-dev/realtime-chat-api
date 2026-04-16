# Real-time Chat API

A scalable real-time chat application built with FastAPI and WebSockets, featuring Redis Pub/Sub for horizontal scaling, JWT authentication, and message persistence.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?logo=fastapi&logoColor=white)
![WebSocket](https://img.shields.io/badge/WebSocket-Enabled-010101?logo=websocket&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-PubSub-DC382D?logo=redis&logoColor=white)

## Features

- **Real-time Messaging** - WebSocket-based instant message delivery
- **Redis Pub/Sub** - Horizontally scalable across multiple server instances
- **Chat Rooms** - Create and join multiple chat rooms
- **Message Persistence** - PostgreSQL storage with message history
- **JWT Authentication** - Secure WebSocket connections
- **Typing Indicators** - Real-time typing status
- **Online Presence** - Track user online/offline status
- **Message Read Receipts** - Know when messages are read

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Client    │◀═══▶│  WebSocket  │◀═══▶│   Client    │
└─────────────┘     │   Server    │     └─────────────┘
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
       ┌───────────┐ ┌───────────┐ ┌───────────┐
       │  Redis    │ │ PostgreSQL│ │  Server   │
       │  Pub/Sub  │ │    DB     │ │ Instance 2│
       └───────────┘ └───────────┘ └───────────┘
```

## Tech Stack

- **Framework**: FastAPI with WebSocket support
- **Real-time**: WebSockets + Redis Pub/Sub
- **Database**: PostgreSQL with SQLAlchemy
- **Cache**: Redis for presence and pub/sub
- **Auth**: JWT tokens
- **Validation**: Pydantic v2

## Installation

```bash
# Clone the repository
git clone https://github.com/AyushAnand-dev/realtime-chat-api.git
cd realtime-chat-api

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env

# Run migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload
```

## API Endpoints

### REST Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Get access token |
| POST | `/api/v1/rooms` | Create chat room |
| GET | `/api/v1/rooms` | List user's rooms |
| GET | `/api/v1/rooms/{room_id}/messages` | Get message history |

### WebSocket Endpoints
| Endpoint | Description |
|----------|-------------|
| `ws://host/ws/{room_id}?token={jwt}` | Connect to chat room |

## WebSocket Message Types

### Client → Server
```json
{"type": "message", "content": "Hello!"}
{"type": "typing", "is_typing": true}
{"type": "read", "message_id": "uuid"}
```

### Server → Client
```json
{"type": "message", "id": "uuid", "user": "john", "content": "Hello!", "timestamp": "..."}
{"type": "typing", "user": "john", "is_typing": true}
{"type": "user_joined", "user": "john"}
{"type": "user_left", "user": "john"}
{"type": "read_receipt", "message_id": "uuid", "read_by": "jane"}
```

## Usage Example

### JavaScript Client
```javascript
const token = 'your-jwt-token';
const roomId = 'room-uuid';
const ws = new WebSocket(`ws://localhost:8000/ws/${roomId}?token=${token}`);

ws.onopen = () => {
  console.log('Connected to chat room');
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  switch (data.type) {
    case 'message':
      console.log(`${data.user}: ${data.content}`);
      break;
    case 'typing':
      console.log(`${data.user} is typing...`);
      break;
    case 'user_joined':
      console.log(`${data.user} joined the room`);
      break;
  }
};

// Send a message
ws.send(JSON.stringify({
  type: 'message',
  content: 'Hello everyone!'
}));

// Send typing indicator
ws.send(JSON.stringify({
  type: 'typing',
  is_typing: true
}));
```

## Project Structure

```
realtime-chat-api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── models/
│   │   ├── user.py
│   │   ├── room.py
│   │   └── message.py
│   ├── schemas/
│   │   ├── user.py
│   │   ├── room.py
│   │   └── message.py
│   ├── api/
│   │   └── routes/
│   │       ├── auth.py
│   │       ├── rooms.py
│   │       └── websocket.py
│   ├── services/
│   │   ├── chat_service.py
│   │   ├── presence_service.py
│   │   └── pubsub_service.py
│   └── core/
│       ├── security.py
│       ├── database.py
│       └── connection_manager.py
├── tests/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## Scaling

The application uses Redis Pub/Sub for horizontal scaling:

1. Each server instance subscribes to room channels
2. When a message is sent, it's published to Redis
3. All server instances receive the message
4. Each instance broadcasts to its connected clients

```bash
# Run multiple instances behind a load balancer
uvicorn app.main:app --port 8001 &
uvicorn app.main:app --port 8002 &
uvicorn app.main:app --port 8003 &
```

## Docker Deployment

```bash
docker-compose up -d
```

## License

MIT License

## Author

**Ayush Anand** - Senior Software Engineer
[![LinkedIn](https://img.shields.io/badge/-LinkedIn-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/in/ayush-anand-830872194/)
[![GitHub](https://img.shields.io/badge/-GitHub-181717?logo=github&logoColor=white)](https://github.com/AyushAnand-dev)
