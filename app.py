import streamlit as st
from utilities.agent import generate_response

# ------------------------
# PAGE CONFIG
# ------------------------
st.set_page_config(
    page_title="Gardenroom Chatbot",
    page_icon="🌿",
    layout="centered"
)

# ------------------------
# HEADER WITH LOGO (TOP LEFT)
# ------------------------
col1, col2 = st.columns([1, 5])

with col1:
    st.image("assets/logo.png", width=200)

with col2:
    st.markdown("<h1 style='margin-bottom:0;'>🌿 Gardenroom Chatbot</h1>", unsafe_allow_html=True)

st.markdown("---")

# ------------------------
# SESSION MEMORY
# ------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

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
    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # Assistant response
    with st.chat_message("assistant"):
        try:
            with st.spinner("Jarvis is thinking..."):
                response = generate_response(prompt)

            st.markdown(response)

        except Exception as e:
            response = f"❌ Error: {e}"
            st.markdown(response)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })
