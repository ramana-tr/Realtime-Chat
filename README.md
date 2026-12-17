# Realtime Chat

A small chat app I built to learn how WebSockets work in practice. You pick a room, type a name, and anything you send shows up in the other open tabs straight away. Messages are saved in SQLite, so when you come back to a room its history is still there.

**Stack:** Python, FastAPI, WebSockets, SQLite on the backend. React with Vite on the frontend. No UI library, no ORM.

## Running it

Backend first:

```
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then the frontend in another terminal:

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in two tabs and send a message — it appears in both.

## How it works

- `GET /api/rooms` lists rooms, `POST /api/rooms` creates one. Three rooms (`general`, `python`, `react`) are seeded on first run.
- Each room has a WebSocket at `/ws/{room}`. The server keeps a set of open sockets per room in `app/manager.py`. When a message comes in, it is checked with Pydantic, saved to the `messages` table, then sent to every socket in that room as `{"type": "message", ...}`.
- Joining and leaving also broadcasts a `{"type": "presence", "online": n}` frame so the header can show who's around.
- On the React side, opening a room fetches its last 50 messages from `/api/rooms/{name}/messages` and then connects the socket. New messages are appended by id, so a reconnect doesn't duplicate anything.

## API

| Method | Path | What it does |
| --- | --- | --- |
| GET | `/api/rooms` | list rooms |
| POST | `/api/rooms` | create a room, body `{"name": "design"}` |
| GET | `/api/rooms/{name}/messages` | last 50 messages, oldest first; `before_id` pages backwards |
| WS | `/ws/{name}` | send `{"sender", "body"}` |

## Tests

```
cd backend
pip install -r requirements-dev.txt
pytest -q
```

The tests cover the REST endpoints plus the socket path — a message sent on the socket comes back to the sender, lands in the history, and reaches a second connected client.

## Known limits

- Anyone can type any name; there's no login.
- Only works with one server process. If you ran two behind a load balancer, sockets on different servers wouldn't hear each other, so you'd need Redis pub/sub between them.
- SQLite is fine for a demo but Postgres would be the next step for real concurrent writes.

Docker is included if you'd rather not set up Python and Node locally: `docker compose up --build`.
