import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s — %(message)s")

from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from utilities.agent import generate_response, make_memory

# ------------------------
# PAGE CONFIG
# ------------------------
st.set_page_config(
    page_title="Gardenroom Chatbot",
    page_icon="🌿",
    layout="centered"
)

# ------------------------
# SIDEBAR
# ------------------------
with st.sidebar:
    dark_mode = st.toggle("🌙 Dark Mode", value=False)
    st.divider()
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.session_state.memory = make_memory()
        st.rerun()

# ------------------------
# THEME CSS
# ------------------------
if dark_mode:
    st.markdown("""
    <style>
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="block-container"] {
        background-color: #1a1a1a !important;
        color: #f0f0f0 !important;
    }
    header[data-testid="stHeader"],
    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"] {
        background-color: #1a1a1a !important;
    }
    [data-testid="stSidebar"],
    [data-testid="stSidebarContent"],
    [data-testid="stSidebarUserContent"] {
        background-color: #2b2b2b !important;
        color: #f0f0f0 !important;
    }
    [data-testid="stChatMessage"],
    [data-testid="stChatMessageContent"] {
        background-color: #2b2b2b !important;
        color: #f0f0f0 !important;
    }
    h1, h2, h3, h4, p, span, label, li {
        color: #f0f0f0 !important;
    }
    .stMarkdown p, .stMarkdown li, .stMarkdown span {
        color: #f0f0f0 !important;
    }
    [data-testid="stSidebar"] button,
    [data-testid="stSidebar"] button p,
    [data-testid="stSidebar"] button span {
        color: #f0f0f0 !important;
    }
    hr {
        border-color: #444 !important;
    }
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background-color: #f4efe6 !important;
        color: #3a2e25 !important;
    }
    [data-testid="stSidebar"],
    [data-testid="stSidebarContent"] {
        background-color: #d8e2dc !important;
        color: #3a2e25 !important;
    }
    [data-testid="stChatMessage"] {
        background-color: #e8f0e9 !important;
        color: #3a2e25 !important;
    }
    h1, h2, h3, h4, p, span, div, label, li {
        color: #3a2e25 !important;
    }
    [data-testid="stSidebar"] button,
    [data-testid="stSidebar"] button p,
    [data-testid="stSidebar"] button span {
        color: #1a1a1a !important;
    }
    </style>
    """, unsafe_allow_html=True)

# ------------------------
# HEADER WITH LOGO
# ------------------------
col1, col2 = st.columns([1, 5])

with col1:
    st.image("assets/logo.png", width=200)

with col2:
    st.markdown("<h1 style='margin-bottom:0;'>🌿 Gardenroom Chatbot</h1>", unsafe_allow_html=True)

st.markdown("---")

# ------------------------
# SESSION STATE
# ------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

if "memory" not in st.session_state:
    st.session_state.memory = make_memory()

# ------------------------
# DISPLAY CHAT HISTORY
# ------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ------------------------
# INPUT AREA
# ------------------------
prompt = st.chat_input("Ask me about hotel services...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Jarvis is thinking..."):
                response = generate_response(prompt, st.session_state.memory)
            st.markdown(response)
        except EnvironmentError as e:
            response = f"⚙️ Configuration error: {e}"
            st.error(response)
        except Exception:
            response = "❌ Something went wrong. Please try again."
            st.error(response)
            logging.getLogger(__name__).exception("Unhandled error during response generation")

    st.session_state.messages.append({"role": "assistant", "content": response})
