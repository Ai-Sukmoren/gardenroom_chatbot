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
# SESSION MEMORY
# ------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ------------------------
# INPUT
# ------------------------
prompt = st.chat_input("Ask me about hotel services...")

if prompt:
    # Store user message
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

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
    st.session_state.messages.append(
        {"role": "assistant", "content": response}
    )
