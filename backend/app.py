import os
from flask import Flask, request, Response, jsonify
from flask_cors import CORS
import ollama
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

app = Flask(__name__)
CORS(app)

DEFAULT_MODEL = os.getenv("MODEL_NAME", "llama3.1")


def _to_ollama_messages(msgs):
    """Streamlit → Ollama message 포맷 변환"""
    out = []
    for m in msgs:
        role = m.get("role")
        if role not in ("user", "assistant", "system", "tool"):
            role = "user"
        out.append({"role": role, "content": m.get("content", "")})
    return out


@app.get("/api/health")
def health():
    return jsonify(status="ok", model=DEFAULT_MODEL)

@app.get("/")
def this_call():
    return jsonify(status="ok", model=DEFAULT_MODEL)

@app.get("/api/models")
def models():
    try:
        data = ollama.list()
        installed = [m.get("model") for m in data.get("models", []) if m.get("model")]
    except Exception:
        installed = []

    # 🎯 내가 지원하려는 주요 무료 오픈소스 모델 세트
    preferred = [
        "llama3",
        "llama3.1",
        "llama3.2",
        "deepseek-coder",
        "deepseek-llm",
        "qwen2",
        "qwen2.5",
        "mistral",
        "mixtral",
        "phi3",
        "gemma2",
        "solar",
        "codellama",
        "falcon",
        "starcoder",
    ]

    # 설치된 모델 중 preferred 교집합만 반환
    names = [m for m in installed if any(m.startswith(p) for p in preferred)]

    return jsonify(models=names)

class Query(BaseModel):
    question: str


@app.post("/v1/getData")
async def get_answer(query: Query):
    if "안녕" in query.question:
        answer = "안녕하세요 😀"
    else:
        answer = f"'{query.question}'에 대한 답변을 준비 중입니다."
    return {"question": query.question, "answer": answer};

@app.post("/api/chat")
def chat():
    try:
        payload = request.get_json(force=True, silent=True) or {}
        messages = _to_ollama_messages(payload.get("messages") or [])
        params = payload.get("params") or {}

        options = {
            "temperature": float(params.get("temperature", 0.7)),
            "top_p": float(params.get("top_p", 0.9)),
        }
        if params.get("seed") is not None:
            options["seed"] = int(params["seed"])
        if params.get("max_tokens") is not None:
            options["num_predict"] = int(params["max_tokens"])

        model = payload.get("model") or os.getenv("MODEL_NAME") or DEFAULT_MODEL

        # 스트리밍 응답 제너레이터
        def generate():
            stream = ollama.chat(
                model=model,
                messages=messages,
                stream=True,
                options=options,
            )
            for chunk in stream:
                piece = (chunk.get("message") or {}).get("content") or ""
                if piece:
                    yield piece

        return Response(generate(), mimetype="text/plain")

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "8080")), threaded=True)
