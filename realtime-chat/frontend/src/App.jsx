import { useCallback, useEffect, useRef, useState } from "react";
import RoomList from "./components/RoomList.jsx";
import MessageList from "./components/MessageList.jsx";
import { WS_URL, createRoom, listMessages, listRooms } from "./api.js";

const NAME_KEY = "chat-name";

export default function App() {
  const [rooms, setRooms] = useState([]);
  const [room, setRoom] = useState("general");
  const [messages, setMessages] = useState([]);
  const [online, setOnline] = useState(0);
  const [status, setStatus] = useState("connecting");
  const [name, setName] = useState(() => localStorage.getItem(NAME_KEY) || "");
  const [draft, setDraft] = useState("");
  const socketRef = useRef(null);

  useEffect(() => {
    listRooms().then(setRooms).catch(() => setStatus("offline"));
  }, []);

  useEffect(() => {
    localStorage.setItem(NAME_KEY, name);
  }, [name]);

  // open the socket whenever the room changes
  useEffect(() => {
    let alive = true;
    setStatus("connecting");
    listMessages(room).then((m) => alive && setMessages(m));

    const ws = new WebSocket(`${WS_URL}/ws/${room}`);
    socketRef.current = ws;

    ws.onopen = () => alive && setStatus("online");
    ws.onclose = () => alive && setStatus("offline");
    ws.onmessage = (ev) => {
      const data = JSON.parse(ev.data);
      if (data.type === "message") {
        setMessages((prev) => (prev.some((m) => m.id === data.message.id) ? prev : [...prev, data.message]));
      } else if (data.type === "presence") {
        setOnline(data.online);
      }
    };

    return () => {
      alive = false;
      ws.close();
    };
  }, [room]);

  const send = useCallback(
    (e) => {
      e.preventDefault();
      const body = draft.trim();
      if (!body || !name.trim()) return;
      if (socketRef.current?.readyState === WebSocket.OPEN) {
        socketRef.current.send(JSON.stringify({ sender: name.trim(), body }));
        setDraft("");
      }
    },
    [draft, name]
  );

  async function handleCreate(roomName) {
    const created = await createRoom(roomName);
    setRooms((prev) => [...prev, created].sort((a, b) => a.name.localeCompare(b.name)));
    setRoom(created.name);
  }

  return (
    <div className="app">
      <RoomList rooms={rooms} current={room} onSelect={setRoom} onCreate={handleCreate} />
      <main className="chat">
        <header>
          <h1># {room}</h1>
          <span className={`status ${status}`}>{status === "online" ? `${online} online` : status}</span>
        </header>
        <MessageList messages={messages} myName={name.trim()} />
        <form className="composer" onSubmit={send}>
          <input
            className="name"
            placeholder="your name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            maxLength={40}
          />
          <input
            className="draft"
            placeholder="write a message"
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            maxLength={1000}
          />
          <button type="submit">Send</button>
        </form>
      </main>
    </div>
  );
}
