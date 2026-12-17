"""Room and message queries."""
from .db import get_conn


def list_rooms() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute("SELECT id, name, created_at FROM rooms ORDER BY name").fetchall()
    return [dict(r) for r in rows]


def get_room(name: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT id, name, created_at FROM rooms WHERE name = ?", (name,)).fetchone()
    return dict(row) if row else None


def create_room(name: str) -> dict:
    with get_conn() as conn:
        cur = conn.execute("INSERT INTO rooms (name) VALUES (?)", (name,))
        row = conn.execute("SELECT id, name, created_at FROM rooms WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


def list_messages(room_id: int, limit: int = 50, before_id: int | None = None) -> list[dict]:
    """Newest `limit` messages, returned oldest-first."""
    with get_conn() as conn:
        if before_id:
            rows = conn.execute(
                """SELECT id, room_id, sender, body, sent_at FROM messages
                   WHERE room_id = ? AND id < ? ORDER BY id DESC LIMIT ?""",
                (room_id, before_id, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                """SELECT id, room_id, sender, body, sent_at FROM messages
                   WHERE room_id = ? ORDER BY id DESC LIMIT ?""",
                (room_id, limit),
            ).fetchall()
    return [dict(r) for r in reversed(rows)]


def add_message(room_id: int, sender: str, body: str) -> dict:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO messages (room_id, sender, body) VALUES (?, ?, ?)", (room_id, sender, body)
        )
        row = conn.execute(
            "SELECT id, room_id, sender, body, sent_at FROM messages WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
    return dict(row)
