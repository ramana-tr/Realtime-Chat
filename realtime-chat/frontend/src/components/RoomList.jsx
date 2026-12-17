import { useState } from "react";

export default function RoomList({ rooms, current, onSelect, onCreate }) {
  const [name, setName] = useState("");

  async function submit(e) {
    e.preventDefault();
    const clean = name.trim().toLowerCase();
    if (!clean) return;
    try {
      await onCreate(clean);
      setName("");
    } catch (err) {
      alert(err.message);
    }
  }

  return (
    <aside className="sidebar">
      <h2>Rooms</h2>
      <ul>
        {rooms.map((r) => (
          <li key={r.id}>
            <button className={r.name === current ? "active" : ""} onClick={() => onSelect(r.name)}>
              # {r.name}
            </button>
          </li>
        ))}
      </ul>
      <form onSubmit={submit} className="new-room">
        <input placeholder="new-room" value={name} onChange={(e) => setName(e.target.value)} />
        <button type="submit">Add</button>
      </form>
    </aside>
  );
}
