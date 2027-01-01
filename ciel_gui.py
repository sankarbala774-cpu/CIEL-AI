import os
import streamlit as st
from ollama import Client
import requests


def get_secret(name, default=None):
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass
    return os.getenv(name, default)


def generate_local_answer(messages, model):
    ollama_host = get_secret("OLLAMA_HOST", "http://localhost:11434")
    client = Client(host=ollama_host)
    response = client.chat(
        model=model,
        messages=messages,
        options={
            "num_predict": 200,
            "temperature": 0.3,
        },
    )
    return response.message.content


def generate_cloud_answer(messages, model):
    api_key = get_secret("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Cloud API key is missing. Add OPENAI_API_KEY to Streamlit Secrets."
        )

    api_url = get_secret(
        "OPENAI_API_URL",
        "https://api.openai.com/v1/chat/completions",
    )
    response = requests.post(
        api_url,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 200,
        },
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    choices = data.get("choices", [])
    if not choices:
        raise RuntimeError("Cloud API returned no answer.")
    return choices[0]["message"]["content"].strip()


def generate_answer(messages, backend, local_model, cloud_model):
    if backend == "Local Ollama":
        try:
            return generate_local_answer(messages, local_model), "Local Ollama"
        except Exception as local_error:
            try:
                return generate_cloud_answer(messages, cloud_model), "Cloud API"
            except Exception as cloud_error:
                raise RuntimeError(
                    f"Both backends failed. Local Ollama: {local_error}. "
                    f"Cloud API: {cloud_error}"
                )

    if backend == "Cloud API":
        try:
            return generate_cloud_answer(messages, cloud_model), "Cloud API"
        except Exception as cloud_error:
            try:
                return generate_local_answer(messages, local_model), "Local Ollama"
            except Exception as local_error:
                raise RuntimeError(
                    f"Both backends failed. Cloud API: {cloud_error}. "
                    f"Local Ollama: {local_error}"
                )

    try:
        return generate_local_answer(messages, local_model), "Local Ollama"
    except Exception as local_error:
        try:
            return generate_cloud_answer(messages, cloud_model), "Cloud API"
        except Exception as cloud_error:
            raise RuntimeError(
                f"Both backends failed. Local Ollama: {local_error}. "
                f"Cloud API: {cloud_error}"
            )


st.set_page_config(
    page_title="CIEL AI",
    page_icon="🤖",
    layout="wide",
)

st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        font-family: "Segoe UI", "Helvetica Neue", sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at top right, rgba(99, 102, 241, 0.14), transparent 28rem),
            linear-gradient(135deg, #090d18 0%, #111827 55%, #0b1020 100%);
        color: #f8fafc;
    }

    .stApp,
    .stApp p,
    .stApp span,
    .stApp label,
    .stApp strong,
    .stApp li,
    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] p {
        color: #f8fafc !important;
    }

    .stApp code {
        color: #c7d2fe !important;
        background: rgba(15, 23, 42, 0.88);
    }

    section[data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.94);
        border-right: 1px solid rgba(148, 163, 184, 0.12);
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 2rem;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 980px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }

    .ciel-hero {
        display: flex;
        align-items: center;
        gap: 18px;
        margin-bottom: 1.25rem;
        padding: 18px 20px;
        border: 1px solid rgba(148, 163, 184, 0.14);
        border-radius: 22px;
        background: rgba(15, 23, 42, 0.72);
        box-shadow: 0 18px 50px rgba(0, 0, 0, 0.22);
        backdrop-filter: blur(14px);
    }

    .ciel-logo {
        display: grid;
        place-items: center;
        width: 54px;
        height: 54px;
        flex: 0 0 54px;
        border-radius: 16px;
        font-size: 28px;
        background: linear-gradient(135deg, #818cf8, #a855f7);
        box-shadow: 0 10px 30px rgba(129, 140, 248, 0.32);
    }

    .ciel-title {
        margin: 0;
        font-size: 2rem;
        line-height: 1.1;
        font-weight: 750;
        letter-spacing: -0.03em;
    }

    .ciel-subtitle {
        margin-top: 6px;
        color: #94a3b8;
        font-size: 0.95rem;
    }

    [data-testid="stChatMessage"] {
        border: 1px solid rgba(148, 163, 184, 0.12);
        border-radius: 18px;
        margin: 0.55rem 0;
        padding: 0.25rem 0.8rem;
        background: rgba(30, 41, 59, 0.68);
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.12);
    }

    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] span {
        color: #f8fafc !important;
        opacity: 1 !important;
    }

    [data-testid="stChatInput"] {
        border-radius: 18px;
    }

    [data-testid="stChatInput"] textarea {
        background: rgba(15, 23, 42, 0.92);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 18px;
        color: #f8fafc;
        padding: 14px 18px;
        box-shadow: 0 14px 38px rgba(0, 0, 0, 0.22);
        caret-color: #a5b4fc;
        opacity: 1;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #94a3b8;
        opacity: 1;
    }

    [data-testid="stChatInput"] textarea:focus {
        border-color: #818cf8;
        box-shadow: 0 0 0 2px rgba(129, 140, 248, 0.18);
    }

    div.stButton > button {
        width: 100%;
        border-radius: 12px;
        border: 1px solid rgba(148, 163, 184, 0.16);
        background: rgba(30, 41, 59, 0.78);
        color: #e2e8f0;
        font-weight: 650;
        padding: 0.65rem 0.8rem;
    }

    div.stButton > button:hover {
        border-color: #818cf8;
        background: rgba(79, 70, 229, 0.18);
        color: #ffffff;
    }

    [data-testid="stStatusWidget"] {
        border-radius: 12px;
    }

    hr {
        border-color: rgba(148, 163, 184, 0.10);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="ciel-hero">
        <div class="ciel-logo">🤖</div>
        <div>
            <p class="ciel-title">CIEL AI</p>
            <div class="ciel-subtitle">Personal intelligence, clear answers, and connected thinking</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.title("⚙️ CIEL Settings")
    st.success("CIEL AI Activated")

    backend = st.selectbox(
        "AI Backend",
        ["Automatic", "Local Ollama", "Cloud API"],
    )

    model = st.selectbox(
        "AI Model",
        ["llama3.2:1b", "qwen3:4b"],
    )

    cloud_model = st.text_input(
        "Cloud Model",
        value=get_secret("OPENAI_MODEL", "gpt-4o-mini"),
        help="OpenAI-compatible model name.",
    )

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask CIEL anything..."):
    st.session_state.messages.append({
        "role": "user",
        "content": prompt,
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("CIEL is thinking..."):
            try:
                messages = [
                    {
                        "role": "system",
                        "content": (
                            "You are CIEL, Bala's personal AI assistant. "
                            "Answer clearly and accurately. "
                            "Respond in English unless Tamil is requested. "
                            "Keep answers concise."
                        ),
                    },
                ] + st.session_state.messages

                answer, active_backend = generate_answer(
                    messages,
                    backend,
                    model,
                    cloud_model,
                )
                st.caption(f"Response backend: {active_backend}")
            except Exception as error:
                answer = f"CIEL Error: {error}"

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
    })
