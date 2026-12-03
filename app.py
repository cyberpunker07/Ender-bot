
import streamlit as st
from google import genai

st.set_page_config(
    page_title="ENDER BOT",
    page_icon="✦",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #080b14;
    color: #edf2ff;
}
[data-testid="stSidebar"] {
    background: #101625;
}
h1 {
    color: #d9c5ff;
    font-size: 42px !important;
}
.stChatMessage {
    background: #121a2a;
    border: 1px solid #26334a;
    border-radius: 16px;
    padding: 14px;
}
.stButton button {
    border-radius: 12px;
    border: 1px solid #8065c9;
    background: #211b3b;
    color: white;
}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("✦ ENDER")
    st.caption("YOUR INTELLIGENT WORKSPACE")
    st.divider()

    if st.button("＋ New conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("### Workspace")
    st.markdown("✦ AI Assistant")
    st.markdown("◈ Research")
    st.markdown("◇ Creative Studio")
    st.divider()
    st.caption("ENDER BOT • VERSION 2.0")

st.title("✦ ENDER BOT")
st.caption("THINK. RESEARCH. CREATE. EXECUTE.")

st.markdown("### Your intelligence workspace")

if "messages" not in st.session_state:
    st.session_state.messages = []

api_key = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=api_key)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask ENDER anything...")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("ENDER is thinking..."):
            try:
                history = "\n".join(
                    f'{m["role"]}: {m["content"]}'
                    for m in st.session_state.messages[-12:]
                )

                response = client.models.generate_content(
                    model="gemini-3.5-flash",
                    contents=history
                )

                answer = response.text or "No response received."

            except Exception as error:
                answer = f"ENDER encountered an error: {error}"

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })
