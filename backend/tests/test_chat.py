"""REST and WebSocket tests. Run with:  pytest -q  (from backend/)"""
import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

_tmp = tempfile.TemporaryDirectory()
os.environ["CHAT_DB"] = str(Path(_tmp.name) / "chat-test.db")

from app.main import app  # noqa: E402

client = TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def _db():
    with TestClient(app):
        yield


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_seeded_rooms():
    names = [r["name"] for r in client.get("/api/rooms").json()]
    assert {"general", "python", "react"} <= set(names)


def test_create_room_and_duplicate():
    r = client.post("/api/rooms", json={"name": "design"})
    assert r.status_code in (201, 409)
    assert client.post("/api/rooms", json={"name": "design"}).status_code == 409
    assert client.post("/api/rooms", json={"name": "Bad Name!"}).status_code == 422


def test_messages_404_for_unknown_room():
    assert client.get("/api/rooms/nope/messages").status_code == 404


def test_websocket_broadcast_and_history():
    with client.websocket_connect("/ws/general") as ws:
        first = ws.receive_json()
        assert first["type"] == "presence"
        ws.send_json({"sender": "ramana", "body": "hello room"})
        event = ws.receive_json()
        while event["type"] != "message":
            event = ws.receive_json()
        assert event["message"]["sender"] == "ramana"
        assert event["message"]["body"] == "hello room"

    history = client.get("/api/rooms/general/messages").json()
    assert history[-1]["body"] == "hello room"


def test_two_clients_both_receive():
    with client.websocket_connect("/ws/python") as a, client.websocket_connect("/ws/python") as b:
        a.receive_json()  # presence
        b.receive_json()
        a.send_json({"sender": "ramana", "body": "hi from a"})
        for ws in (a, b):
            online = ws.receive_json()
            message = ws.receive_json()
            kinds = {online["type"], message["type"]}
            assert "message" in kinds
