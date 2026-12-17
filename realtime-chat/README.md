# Realtime Chat
### FastAPI WebSockets · SQLite · React

A multi-room chat app: messages go over a WebSocket, are saved to SQLite, and every connected
client in the room sees them instantly. Opening an older room reloads its history from the API.

| | |
|---|---|
| **Backend** | Python 3.12, FastAPI, WebSockets, Pydantic, SQLite (raw SQL) |
| **Frontend** | React 18 + Vite, plain JavaScript, CSS (no UI library) |
| **Tests** | pytest, including WebSocket tests through `TestClient` |

## Features
- Create rooms (`POST /api/rooms`) — seeded with `general`, `python`, `react`
- Live messaging over `ws://localhost:8000/ws/{room}` with a small JSON protocol
  (`{"type": "message"}` and `{"type": "presence", "online": n}`)
- Message history stored in SQLite; `GET /api/rooms/{name}/messages?limit=50&before_id=`
- Presence count per room, and dead sockets cleaned up on send failure
- Input validation: 404 for unknown rooms, 409 for duplicate rooms, 422 for bad room names,
  error frame for an empty sender or body

## Quick start
**1. Backend**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload                         # http://localhost:8000/docs
```

**2. Frontend** (second terminal)
```bash
cd frontend
npm install
npm run dev                                           # http://localhost:5173
```
Open two browser tabs to see messages arrive live.

**3. Tests**
```bash
cd backend
pip install -r requirements-dev.txt
pytest -q
```

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | service check |
| GET | `/api/rooms` | list rooms |
| POST | `/api/rooms` | create a room (`{"name": "design"}`) |
| GET | `/api/rooms/{name}/messages` | last 50 messages, oldest first; `before_id` pages backwards |
| WS | `/ws/{name}` | send `{"sender", "body"}`; receive `message` / `presence` / `error` frames |

## Project layout
```
backend/
  app/db.py        SQLite connection, schema, seed rooms
  app/store.py     all SQL
  app/manager.py   ConnectionManager — tracks sockets per room, broadcasts
  app/main.py      REST routes + the WebSocket endpoint
  tests/test_chat.py
frontend/
  src/api.js       fetch helpers
  src/App.jsx      socket lifecycle, room state
  src/components/  RoomList, MessageList
scripts/           (none needed)
```

## How the socket part works
1. The browser opens `ws://localhost:8000/ws/{room}`.
2. `ConnectionManager.connect` accepts it and adds it to that room's set.
3. The client sends `{"sender": "ramana", "body": "hi"}`; the server validates it with Pydantic,
   writes the row to SQLite, and broadcasts the saved message (with its id and timestamp) to
   everyone in the room.
4. On disconnect the socket is removed and the new online count is broadcast.
5. The React side ignores a message it already has by id, so a reconnect can't duplicate.

## Docker
```bash
docker compose up --build
# API http://localhost:8000, UI http://localhost:8080
```

## What I would add next
- JWT login instead of a typed display name
- A single Redis pub/sub backplane so several API instances can broadcast to each other
- Postgres instead of SQLite for concurrent writes

## Talking points
- Why a WebSocket rather than polling, and what the server does when a send fails.
- How room state stays consistent when someone joins mid-conversation (history from the API,
  new messages from the socket).
- Where the app would break if two servers ran behind a load balancer, and how pub/sub fixes it.
