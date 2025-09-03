// src/api/api.ts
import axios from "axios";
import type { Message } from "../types/message";

// 📌 백엔드 서버 URL
// Codespaces나 로컬환경에 따라 바꿔주세요.
// 예: 로컬 -> "http://127.0.0.1:8080/api"
// 예: Codespaces -> "https://<codespace-id>-8080.app.github.dev/api"
const BASE_URL =
    import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8080/api";

// 📌 모델 목록 가져오기
export async function fetchModels(): Promise<string[]> {
    try {
        const res = await axios.get(`${BASE_URL}/models`);
        return res.data.models || [];
    } catch (err) {
        console.error("모델 목록 불러오기 실패:", err);
        return [];
    }
}

// 📌 대화 요청 (채팅)
export async function sendMessage(
    model: string,
    messages: Message[],
    params?: {
        temperature?: number;
        top_p?: number;
        max_tokens?: number;
        seed?: number;
    }
): Promise<string> {
    try {
        const payload = {
            model,
            messages,
            params: {
                temperature: params?.temperature ?? 0.7,
                top_p: params?.top_p ?? 0.9,
                max_tokens: params?.max_tokens ?? 768,
                ...(params?.seed ? { seed: params.seed } : {}),
            },
        };

        const res = await axios.post(`${BASE_URL}/chat`, payload);
        return res.data.reply || "";
    } catch (err) {
        console.error("채팅 API 호출 실패:", err);
        return "⚠️ 서버와 통신할 수 없습니다.";
    }
}
