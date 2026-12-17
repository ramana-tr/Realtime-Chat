import { useEffect, useRef } from "react";

export default function MessageList({ messages, myName }) {
  const endRef = useRef(null);
  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <div className="messages">
      {messages.map((m) => (
        <div key={m.id} className={`bubble ${m.sender === myName ? "mine" : ""}`}>
          <span className="sender">{m.sender}</span>
          <p>{m.body}</p>
          <time>{m.sent_at.slice(11, 16)}</time>
        </div>
      ))}
      <div ref={endRef} />
    </div>
  );
}
