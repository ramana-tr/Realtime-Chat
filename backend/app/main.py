"""Realtime chat API — FastAPI WebSockets + SQLite history.

Run locally:  uvicorn app.main:app --reload
Docs:         http://localhost:8000/docs
"""
import sqlite3

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from . import store
from .db import init_db
from .manager import manager
from .schemas import Message, MessageIn, Room, RoomIn

app = FastAPI(title="Realtime Chat API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.on_event("startup")
def _startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/rooms", response_model=list[Room])
def get_rooms():
    return store.list_rooms()


@app.post("/api/rooms", response_model=Room, status_code=201)
def post_room(room: RoomIn):
    if store.get_room(room.name):
        raise HTTPException(409, "room already exists")
    try:
        return store.create_room(room.name)
    except sqlite3.IntegrityError:
        raise HTTPException(409, "room already exists")


@app.get("/api/rooms/{name}/messages", response_model=list[Message])
def get_messages(name: str, limit: int = Query(50, ge=1, le=200), before_id: int | None = None):
    room = store.get_room(name)
    if not room:
        raise HTTPException(404, "room not found")
    return store.list_messages(room["id"], limit, before_id)


@app.websocket("/ws/{name}")
async def chat_socket(ws: WebSocket, name: str):
    room = store.get_room(name)
    if not room:
        await ws.close(code=4404)
        return
    await manager.connect(name, ws)
    await manager.broadcast(name, {"type": "presence", "online": manager.online(name)})
    try:
        while True:
            data = await ws.receive_json()
            try:
                msg = MessageIn(**data)
            except Exception:
                await ws.send_json({"type": "error", "detail": "sender and body are required"})
                continue
            saved = store.add_message(room["id"], msg.sender, msg.body.strip())
            await manager.broadcast(name, {"type": "message", "message": saved})
    except WebSocketDisconnect:
        manager.disconnect(name, ws)
        await manager.broadcast(name, {"type": "presence", "online": manager.online(name)})
