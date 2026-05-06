import streamlit as st
from openai import OpenAI
import os

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Groq AI Chatbot",
    page_icon="⚡",
    layout="centered"
)

# ─────────────────────────────────────────────────────────────
# LOAD API KEY SECURELY
# ─────────────────────────────────────────────────────────────
# Option 1: Streamlit Cloud Secrets
api_key = st.secrets.get("GROQ_API_KEY")

# Option 2: Environment Variable (Local)
if not api_key:
    api_key = os.getenv("GROQ_API_KEY")

# ─────────────────────────────────────────────────────────────
# MODELS
# ─────────────────────────────────────────────────────────────
MODELS = {
    "llama-3.3-70b-versatile": "Llama 3.3 70B",
    "llama-3.1-8b-instant": "Llama 3.1 Instant",
    "mixtral-8x7b-32768": "Mixtral 8x7B",
    "gemma2-9b-it": "Gemma 2 9B",
}

# ─────────────────────────────────────────────────────────────
# PERSONAS
# ─────────────────────────────────────────────────────────────
PERSONAS = {
    "🤖 Assistant": {
        "subtitle": "Helpful AI assistant",
        "system": (
            "You are a helpful AI assistant. "
            "Give concise and accurate answers."
        )
    },

    "💻 Coding Expert": {
        "subtitle": "Programming mentor",
        "system": (
            "You are an expert software engineer. "
            "Write clean code with explanations."
        )
    },

    "📚 Tutor": {
        "subtitle": "Educational guide",
        "system": (
            "You are a patient tutor. "
            "Explain concepts step-by-step."
        )
    },

    "😊 Friendly": {
        "subtitle": "Casual conversation",
        "system": (
            "You are a warm and friendly AI companion."
        )
    }
}

# ─────────────────────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

if "model" not in st.session_state:
    st.session_state.model = list(MODELS.keys())[0]

if "persona" not in st.session_state:
    st.session_state.persona = list(PERSONAS.keys())[0]

# ─────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────
with st.sidebar:

    st.title("⚡ Settings")

    st.success("✅ API Key Loaded Securely")

    st.markdown("### Select Model")

    st.session_state.model = st.selectbox(
        "Model",
        options=list(MODELS.keys()),
        format_func=lambda x: MODELS[x]
    )

    st.markdown("### Select Persona")

    st.session_state.persona = st.selectbox(
        "Persona",
        options=list(PERSONAS.keys())
    )

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.5,
        value=0.7,
        step=0.1
    )

    max_tokens = st.slider(
        "Max Tokens",
        min_value=128,
        max_value=4096,
        value=1024,
        step=128
    )

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# ─────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────
persona = PERSONAS[st.session_state.persona]

st.title("⚡ Groq AI Chatbot")
st.caption(persona["subtitle"])

# ─────────────────────────────────────────────────────────────
# DISPLAY CHAT
# ─────────────────────────────────────────────────────────────
for msg in st.session_state.messages:

    if msg["role"] == "user":
        with st.chat_message("user"):
            st.markdown(msg["content"])

    elif msg["role"] == "assistant":
        with st.chat_message("assistant"):
            st.markdown(msg["content"])

# ─────────────────────────────────────────────────────────────
# EMPTY STATE
# ─────────────────────────────────────────────────────────────
if not st.session_state.messages:

    st.info("""
    👋 Welcome to Groq AI Chatbot

    Features:
    - Multiple Groq models
    - AI personas
    - Fast responses
    - Secure API key handling
    """)

# ─────────────────────────────────────────────────────────────
# CHAT INPUT
# ─────────────────────────────────────────────────────────────
prompt = st.chat_input("Ask anything...")

if prompt:

    if not api_key:
        st.error("❌ GROQ_API_KEY not found.")
        st.stop()

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # Build messages
    api_messages = [
        {
            "role": "system",
            "content": persona["system"]
        }
    ] + st.session_state.messages

    # Groq Client
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"
    )

    try:

        with st.spinner("⚡ Generating response..."):

            response = client.chat.completions.create(
                model=st.session_state.model,
                messages=api_messages,
                temperature=temperature,
                max_tokens=max_tokens
            )

            reply = response.choices[0].message.content

            # Save assistant reply
            st.session_state.messages.append({
                "role": "assistant",
                "content": reply
            })

    except Exception as e:
        st.error(f"Error: {str(e)}")

    st.rerun()