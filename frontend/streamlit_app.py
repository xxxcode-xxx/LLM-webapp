import json
import requests
import streamlit as st
from pathlib import Path
from uuid import uuid4
from datetime import datetime

# ============ 데이터 저장소 ============
DATA_DIR = Path("data/conversations")
DATA_DIR.mkdir(parents=True, exist_ok=True)
INDEX_FILE = DATA_DIR / "index.json"

# 세션 상태 안전 초기화
if "conv_id" not in st.session_state:
    st.session_state.conv_id = str(uuid4())
if "conv_title" not in st.session_state:
    st.session_state.conv_title = "Untitled chat"
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "You are a helpful assistant."}
    ]


def _load_index():
    if INDEX_FILE.exists():
        try:
            return json.loads(INDEX_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"items": []}


def _save_index(index):
    INDEX_FILE.write_text(
        json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def list_conversations():
    idx = _load_index()
    return sorted(idx["items"], key=lambda x: x.get("updated", ""), reverse=True)


def save_conversation(conv_id, messages, title=None):
    conv_path = DATA_DIR / f"{conv_id}.json"
    conv = {
        "id": conv_id,
        "title": title or _auto_title_from(messages),
        "updated": datetime.now().isoformat(timespec="seconds"),
        "messages": messages,
    }
    conv_path.write_text(
        json.dumps(conv, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    idx = _load_index()
    ids = [it["id"] for it in idx["items"]]
    if conv_id in ids:
        i = ids.index(conv_id)
        idx["items"][i]["title"] = conv["title"]
        idx["items"][i]["updated"] = conv["updated"]
    else:
        idx["items"].append(
            {"id": conv_id, "title": conv["title"], "updated": conv["updated"]}
        )
    _save_index(idx)


def load_conversation(conv_id):
    conv_path = DATA_DIR / f"{conv_id}.json"
    if not conv_path.exists():
        return None
    return json.loads(conv_path.read_text(encoding="utf-8"))


def delete_conversation(conv_id):
    (DATA_DIR / f"{conv_id}.json").unlink(missing_ok=True)
    idx = _load_index()
    idx["items"] = [it for it in idx["items"] if it["id"] != conv_id]
    _save_index(idx)


def _auto_title_from(messages):
    for m in messages:
        if m.get("role") == "user":
            t = (m.get("content") or "").strip().replace("\n", " ")
            return (t[:30] + "…") if len(t) > 30 else (t or "Untitled chat")
    return "Untitled chat"


def sanitize_history(msgs):
    cleaned = []
    for m in msgs or []:
        role = (m or {}).get("role", "user")
        content = str((m or {}).get("content", ""))
        if role == "system":
            continue
        if not content.strip():
            continue
        if role not in ("user", "assistant", "system", "tool"):
            role = "user"
        cleaned.append({"role": role, "content": content})
    return cleaned


def build_payload(model_name, msgs, temperature, top_p, max_tokens, use_seed, seed):
    safe_msgs = []
    for m in msgs or []:
        safe_msgs.append(
            {"role": str(m.get("role", "user")), "content": str(m.get("content", ""))}
        )

    params = {
        "temperature": float(temperature),
        "top_p": float(top_p),
        "max_tokens": int(max_tokens),
    }
    if use_seed:
        params["seed"] = int(seed)

    return {"model": str(model_name), "messages": safe_msgs, "params": params}


# ============ Streamlit 설정 ============
st.set_page_config(page_title="YSH Master", page_icon="🐶", layout="wide")

# 테마 상태
if "theme" not in st.session_state:
    st.session_state.theme = "light"


# CSS 변수 적용
def apply_theme():
    if st.session_state.theme == "light":
        st.markdown(
            """
            <style>
            :root{
                --bg-color:#ffffff;
                --text-color:#000000;
                --sidebar-bg:#f4f4f4;

                --input-bg:#ffffff;
                --input-text:#000000;
                --placeholder:#333333;
                --control-border:#888888;

                --btn-bg:transparent;
                --btn-text:#000000;
                --btn-border:#888888;
                --btn-border-hover:#555555;

                --chat-msg-bg:#fafafa;

                --chat-input-border:#888888; /* 요구: 라이트=회색 */
            }

            html, body, [class^="st"], .stApp { background-color: var(--bg-color) !important; color: var(--text-color) !important; }
            section[data-testid="stSidebar"] { background-color: var(--sidebar-bg) !important; color: var(--text-color) !important; }

            /* 공통 인풋 */
            .stTextInput input, .stTextArea textarea,
            div[data-baseweb="input"] input,
            div[data-baseweb="textarea"] textarea {
                background-color: var(--input-bg) !important;
                color: var(--input-text) !important;
                border: 1px solid var(--control-border) !important;
                border-radius: 6px !important;
            }

            /* 드롭다운 */
            div[data-baseweb="select"] > div {
                background-color: var(--input-bg) !important;
                color: var(--input-text) !important;
                border: 1px solid var(--control-border) !important;
                border-radius: 6px !important;
            }

            /* 채팅 입력창(중요) */
            div[data-testid="stChatInput"] { background: var(--bg-color) !important; border-top: 1px solid var(--control-border) !important; }
            .stChatInput textarea {
                background-color: var(--input-bg) !important;
                color: var(--input-text) !important;
                border: 1px solid var(--chat-input-border) !important;
                border-radius: 6px !important;
            }
            .stChatInput textarea::placeholder {
                color: var(--placeholder) !important;
                opacity: 1 !important;
            }

            /* 버튼 - 모두 투명 배경 */
            button, button[kind="secondary"], button[kind="primary"]{
                background-color: var(--btn-bg) !important;
                color: var(--btn-text) !important;
                border: 1px solid var(--btn-border) !important;
                border-radius: 8px !important;
            }
            button:hover{ border-color: var(--btn-border-hover) !important; }

            /* 채팅 말풍선 */
            .stChatMessage { background-color: var(--chat-msg-bg) !important; color: var(--text-color) !important; }
            </style>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <style>
            :root{
                --bg-color:#1b1b1b;
                --text-color:#f5f5f5;
                --sidebar-bg:#252525;

                --input-bg:#2e2e2e;
                --input-text:#ffffff;
                --placeholder:#d0d0d0;
                --control-border:#666666;

                --btn-bg:transparent;            /* 요구: 다크에서도 버튼 배경 제거 */
                --btn-text:#f5f5f5;
                --btn-border:#bdbdbd;
                --btn-border-hover:#ffffff;

                --chat-msg-bg:#232323;

                --chat-input-border:#ffffff;     /* 요구: 다크=흰색 테두리 */
            }

            html, body, [class^="st"], .stApp { background-color: var(--bg-color) !important; color: var(--text-color) !important; }
            section[data-testid="stSidebar"] { background-color: var(--sidebar-bg) !important; color: var(--text-color) !important; }

            /* 공통 인풋 */
            .stTextInput input, .stTextArea textarea,
            div[data-baseweb="input"] input,
            div[data-baseweb="textarea"] textarea {
                background-color: var(--input-bg) !important;
                color: var(--input-text) !important;
                border: 1px solid var(--control-border) !important;
                border-radius: 6px !important;
            }

            /* 드롭다운 */
            div[data-baseweb="select"] > div {
                background-color: var(--input-bg) !important;
                color: var(--input-text) !important;
                border: 1px solid var(--control-border) !important;
                border-radius: 6px !important;
            }

            /* 채팅 입력창(중요) */
            div[data-testid="stChatInput"] { background: var(--bg-color) !important; border-top: 1px solid var(--control-border) !important; }
            .stChatInput textarea {
                background-color: var(--input-bg) !important;
                color: var(--input-text) !important;
                border: 1px solid var(--chat-input-border) !important; /* 흰색 윤곽선 */
                border-radius: 6px !important;
            }
            .stChatInput textarea::placeholder { color: var(--placeholder) !important; opacity: 1 !important; }

            /* 버튼 - 모두 투명 배경 */
            button, button[kind="secondary"], button[kind="primary"]{
                background-color: var(--btn-bg) !important;
                color: var(--btn-text) !important;
                border: 1px solid var(--btn-border) !important;
                border-radius: 8px !important;
            }
            button:hover{ border-color: var(--btn-border-hover) !important; }

            /* 채팅 말풍선 */
            .stChatMessage { background-color: var(--chat-msg-bg) !important; color: var(--text-color) !important; }
            </style>
            """,
            unsafe_allow_html=True,
        )


apply_theme()

# ============ 사이드바 ============
if st.sidebar.button("🌞/🌙 Toggle Theme"):
    st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"
    apply_theme()
    st.rerun()

st.sidebar.subheader("💬 Conversations")
items = list_conversations()
by_id = {it["id"]: it for it in items}
conv_ids = [it["id"] for it in items if it.get("id")]


def _fmt(cid: str):
    it = by_id.get(cid)
    if not it:
        return "(missing)"
    return (
        f'{it.get("title","Untitled chat")} ({it.get("updated","").replace("T"," ")})'
    )


def _on_select_change():
    cid = st.session_state.get("open_conv_id")
    if cid:
        st.session_state.conv_id = cid
        conv = load_conversation(cid)
        if conv:
            st.session_state.messages = conv.get("messages", [])
        st.rerun()


if conv_ids:
    st.sidebar.selectbox(
        "Select conversation",
        options=conv_ids,
        format_func=_fmt,
        index=0,
        key="open_conv_id",
        on_change=_on_select_change,
    )
else:
    st.sidebar.info("저장된 대화가 없습니다.")

if st.sidebar.button("➕ New chat", use_container_width=True):
    new_id = str(uuid4())
    st.session_state.conv_id = new_id
    st.session_state.conv_title = "Untitled chat"
    st.session_state.messages = [
        {"role": "system", "content": "You are a helpful assistant."}
    ]
    save_conversation(new_id, st.session_state.messages, st.session_state.conv_title)
    st.rerun()

if st.sidebar.button("🗑️ Delete current", use_container_width=True):
    delete_conversation(st.session_state["conv_id"])
    st.session_state.conv_id = str(uuid4())
    st.session_state.conv_title = "Untitled chat"
    st.session_state.messages = [
        {"role": "system", "content": "You are a helpful assistant."}
    ]
    st.rerun()

# Settings
st.sidebar.header("⚙️ Settings")
backend_url = st.sidebar.text_input("Flask API Base URL", value="http://127.0.0.1:8080")

if st.sidebar.button("🔄 Reset chat"):
    st.session_state.messages = [
        {"role": "system", "content": "You are a helpful assistant."}
    ]
    st.rerun()

# 모델 목록
model_list = []
try:
    r = requests.get(f"{backend_url}/api/models", timeout=5)
    if r.ok:
        model_list = r.json().get("models", [])
except Exception:
    pass
if not model_list:
    model_list = ["llama3.1", "llama3.2", "llama4:scout"]

model_name = st.sidebar.selectbox("Model", options=model_list, index=0)

with st.sidebar.expander("Advanced params"):
    temperature = st.slider("temperature", 0.0, 1.5, 0.7, 0.05)
    top_p = st.slider("top_p", 0.0, 1.0, 0.9, 0.05)
    max_tokens = st.number_input("max_tokens", min_value=1, max_value=8192, value=768)
    seed = st.number_input("seed", min_value=0, value=0)
    use_seed = st.checkbox("Use seed", value=False)

# ============ 본문 ============
st.image("frontend/assets/image1.jpg", width=150)  # 이미지 경로 주의!
st.title("YSH Master에게 무엇이든 물어보세요!")

# 대화 출력
for i, m in enumerate(st.session_state.get("messages", [])):
    if m.get("role") == "system":
        continue
    role = "user" if m.get("role") == "user" else "assistant"
    content = (m.get("content") or "").strip()
    if not content:
        continue
    with st.chat_message(role):
        st.markdown(content)

prompt = st.chat_input("메시지를 입력하세요…")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    accumulated = ""
    assistant_container = None
    placeholder = None
    try:
        payload = build_payload(
            model_name,
            st.session_state.messages,
            temperature,
            top_p,
            max_tokens,
            use_seed,
            seed,
        )
        with requests.post(
            f"{backend_url}/api/chat", json=payload, stream=True, timeout=600
        ) as r:
            r.raise_for_status()
            for chunk in r.iter_content(chunk_size=1024, decode_unicode=True):
                if not chunk:
                    continue
                if assistant_container is None:
                    assistant_container = st.chat_message("assistant")
                    placeholder = assistant_container.empty()
                accumulated += chunk
                placeholder.markdown(accumulated)

    except Exception as e:
        st.chat_message("assistant").error(f"❌ 오류: {e}")

    else:
        if accumulated.strip():
            st.session_state.messages.append(
                {"role": "assistant", "content": accumulated}
            )
            st.session_state.conv_title = _auto_title_from(st.session_state.messages)
            save_conversation(
                st.session_state.conv_id,
                st.session_state.messages,
                st.session_state.conv_title,
            )
