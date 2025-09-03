import { useEffect, useState } from "react";
import { fetchModels, sendMessage } from "./api/api";
import type { Message } from "./types/message";
import Chat from "./components/Chat";

function App() {
  const [models, setModels] = useState<string[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [selectedModel, setSelectedModel] = useState("");

  // 처음 렌더링 시 모델 목록 가져오기
  useEffect(() => {
    async function loadModels() {
      try {
        const list = await fetchModels();
        setModels(list);
        if (list.length > 0) setSelectedModel(list[0]);
      } catch (err) {
        console.error("모델 목록 로드 실패:", err);
      }
    }
    loadModels();
  }, []);

  // 전송 버튼 누르면 실행
  const handleSend = async () => {
    if (!input.trim()) return;
    const newMessage: Message = { role: "user", content: input };
    const updatedMessages = [...messages, newMessage];
    setMessages(updatedMessages);
    setInput("");

    console.log("📨 API 호출 시도:", selectedModel, updatedMessages);

    const reply = await sendMessage(selectedModel, updatedMessages);
    console.log("📩 API 응답:", reply);

    setMessages([...updatedMessages, { role: "assistant", content: reply }]);
  };

  return (
    <div style={{ padding: "2rem" }}>
      <h1>🦙 LLM React WebApp</h1>

      {/* 모델 선택 */}
      <div>
        <label>모델 선택: </label>
        <select
          value={selectedModel}
          onChange={(e) => setSelectedModel(e.target.value)}
        >
          {models.map((m) => (
            <option key={m} value={m}>
              {m}
            </option>
          ))}
        </select>
      </div>

      {/* 채팅 메시지 */}
      <Chat messages={messages} />

      {/* 입력창 */}
      <div style={{ marginTop: "1rem" }}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }}
          style={{ display: "flex", gap: "0.5rem", marginTop: "1rem" }}
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            style={{ flex: 1 }}
            placeholder="메시지를 입력하세요…"
          />
          <button type="submit">전송</button>
        </form>
      </div>
    </div>
  );
}

export default App;
