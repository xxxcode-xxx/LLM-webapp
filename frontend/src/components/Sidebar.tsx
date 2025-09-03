// src/components/Sidebar.tsx
import React from "react";

interface SidebarProps {
  onNewChat: () => void;
  onDeleteChat: () => void;
}

const Sidebar: React.FC<SidebarProps> = ({ onNewChat, onDeleteChat }) => {
  return (
    <div
      style={{
        width: "220px",
        padding: "1rem",
        backgroundColor: "#f4f4f4",
        borderRight: "1px solid #ddd",
        height: "100vh",
      }}
    >
      <h3>💬 Conversations</h3>
      <button onClick={onNewChat} style={{ width: "100%", marginBottom: "0.5rem" }}>
        ➕ New chat
      </button>
      <button onClick={onDeleteChat} style={{ width: "100%" }}>
        🗑️ Delete current
      </button>
    </div>
  );
};

export default Sidebar;
