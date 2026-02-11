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

st.title("🌿 Gardenroom Chatbot")

# ------------------------
# SIDEBAR
# ------------------------
with st.sidebar:
    st.header("Settings")
    if st.button("🗑 Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# ------------------------
# SESSION STATE INIT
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
# USER INPUT
# ------------------------
prompt = st.chat_input("Ask me anything...")

if prompt:
    # Save user message
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate assistant response
    with st.chat_message("assistant"):
        try:
            with st.spinner("Jarvis is thinking..."):
                response = generate_response(prompt)

            st.markdown(response)

        except Exception as e:
            response = f"❌ Error: {str(e)}"
            st.error(response)

    # Save assistant message
    st.session_state.messages.append(
        {"role": "assistant", "content": response}
    )
