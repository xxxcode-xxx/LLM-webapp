// src/components/Chat.tsx
import React from "react";
import type { Message } from "../types/message";

interface ChatProps {
  messages: Message[];
}

const Chat: React.FC<ChatProps> = ({ messages }) => {
  return (
    <div style={{ padding: "1rem" }}>
      {messages.map((msg, idx) => (
        <div
          key={idx}
          style={{
            margin: "0.5rem 0",
            textAlign: msg.role === "user" ? "right" : "left",
          }}
        >
          <div
            style={{
              display: "inline-block",
              padding: "0.5rem 1rem",
              borderRadius: "8px",
              backgroundColor: msg.role === "user" ? "#d1e7ff" : "#f1f1f1",
            }}
          >
            {msg.content}
          </div>
        </div>
      ))}
    </div>
  );
};

export default Chat;
