const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
export const WS_URL = API.replace(/^http/, "ws");

export async function listRooms() {
  const r = await fetch(`${API}/api/rooms`);
  if (!r.ok) throw new Error("Failed to load rooms");
  return r.json();
}

export async function listMessages(room) {
  const r = await fetch(`${API}/api/rooms/${room}/messages?limit=50`);
  if (!r.ok) throw new Error("Failed to load messages");
  return r.json();
}

export async function createRoom(name) {
  const r = await fetch(`${API}/api/rooms`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name }),
  });
  const body = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof body.detail === "string" ? body.detail : "Could not create room");
  return body;
}
