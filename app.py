
import streamlit as st
from google import genai
import time
import uuid
from datetime import datetime

# ==========================================
# ENDER BOT V3 | CORE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="ENDER BOT | AI Workspace",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

MODEL = "gemini-3.5-flash"

SYSTEM_PROMPT = """
You are ENDER, an intelligent and helpful AI assistant.

Your personality:
- Intelligent, clear, friendly and professional.
- Explain complicated topics in simple language.
- Give detailed answers when necessary.
- Help with research, education, programming,
  brainstorming, writing and problem solving.
- Never pretend to have performed an action
  or accessed information that you have not.
- Clearly communicate your limitations.
- Format answers with headings and readable lists.
"""

# ==========================================
# PREMIUM INTERFACE
# ==========================================

st.markdown("""
<style>

/* MAIN APPLICATION */
.stApp {
    background: #080c18;
    color: #f4f6ff;
}

[data-testid="stHeader"] {
    background: rgba(8,12,24,0.95);
}

[data-testid="stMain"] {
    background: #080c18;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background: #0d1425;
    border-right: 1px solid #202c45;
}

[data-testid="stSidebar"] * {
    color: #e9edff !important;
}

/* HEADINGS */
h1, h2, h3 {
    color: #f5f6ff !important;
    letter-spacing: -0.5px;
}

/* GENERAL TEXT */
.stMarkdown,
.stMarkdown p,
.stMarkdown li {
    color: #e4eaff;
}

/* CHAT MESSAGES */
[data-testid="stChatMessage"] {
    background: #121c30 !important;
    border: 1px solid #263653 !important;
    border-radius: 17px !important;
    padding: 16px !important;
    margin-bottom: 12px !important;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] h1,
[data-testid="stChatMessage"] h2,
[data-testid="stChatMessage"] h3 {
    color: #f5f7ff !important;
}

/* CHAT INPUT AREA */
[data-testid="stChatInput"] {
    background: #111a2c !important;
    border: 1px solid #7055ce !important;
    border-radius: 17px !important;
}

[data-testid="stChatInput"] textarea {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
    background: transparent !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #aebbd2 !important;
    -webkit-text-fill-color: #aebbd2 !important;
    opacity: 1 !important;
}

/* BUTTONS */
.stButton button {
    background: #192640 !important;
    color: #ffffff !important;
    border: 1px solid #344767 !important;
    border-radius: 11px !important;
    transition: 0.2s ease;
    min-height: 42px;
}

.stButton button:hover {
    background: #293b61 !important;
    border-color: #987cff !important;
}

/* DOWNLOAD BUTTON */
.stDownloadButton button {
    background: #192640 !important;
    color: white !important;
    border-radius: 10px !important;
}

/* INPUTS */
.stTextInput input {
    background: #111a2c !important;
    color: white !important;
    border: 1px solid #344767 !important;
}

/* DIVIDERS */
hr {
    border-color: #263653 !important;
}

/* CUSTOM BRAND */
.ender-brand {
    font-size: 29px;
    font-weight: 850;
    letter-spacing: 1px;
    color: #ffffff;
}

.ender-brand span {
    color: #a78bfa;
}

.ender-subtitle {
    color: #91a2c3;
    font-size: 12px;
    letter-spacing: 2px;
}

.ender-hero {
    padding: 25px 22px;
    border-radius: 20px;
    background: linear-gradient(130deg,#182746,#191633,#101b32);
    border: 1px solid #39456b;
    margin-bottom: 22px;
}

.ender-tag {
    color: #b6a4ff;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: bold;
}

.ender-hero h2 {
    font-size: 28px;
    margin-bottom: 5px;
}

.ender-hero p {
    color: #b9c6df;
}

/* MOBILE RESPONSIVENESS */
@media (max-width: 768px) {
    .ender-brand {
        font-size: 25px;
    }

    .ender-hero {
        padding: 19px 15px;
    }

    .ender-hero h2 {
        font-size: 23px;
    }

    [data-testid="stChatMessage"] {
        padding: 11px !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION MANAGEMENT
# ==========================================

if "chats" not in st.session_state:
    st.session_state.chats = {
        "Chat 1": []
    }

if "active_chat" not in st.session_state:
    st.session_state.active_chat = "Chat 1"

if "chat_counter" not in st.session_state:
    st.session_state.chat_counter = 1

if "last_error" not in st.session_state:
    st.session_state.last_error = ""


# ==========================================
# GEMINI CONNECTION
# ==========================================

client = None
api_error = None

try:
    api_key = st.secrets["GEMINI_API_KEY"]

    if api_key:
        client = genai.Client(api_key=api_key)
    else:
        api_error = "Your Gemini API key is empty."

except Exception:
    api_error = (
        "GEMINI_API_KEY is missing. "
        "Add it to your Streamlit app secrets."
    )


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown(
        '<div class="ender-brand">✦ ENDER<span>.</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="ender-subtitle">INTELLIGENCE WORKSPACE</div>',
        unsafe_allow_html=True
    )

    st.divider()

    if st.button(
        "＋  New conversation",
        use_container_width=True
    ):
        st.session_state.chat_counter += 1

        name = f"Chat {st.session_state.chat_counter}"

        st.session_state.chats[name] = []
        st.session_state.active_chat = name
        st.rerun()

    st.markdown("### YOUR CHATS")

    for chat_name in reversed(list(st.session_state.chats.keys())):

        active = (
            chat_name == st.session_state.active_chat
        )

        label = ("● " if active else "○ ") + chat_name

        if st.button(
            label,
            key="history_" + chat_name,
            use_container_width=True
        ):
            st.session_state.active_chat = chat_name
            st.rerun()

    st.divider()

    st.markdown("### WORKSPACE")

    st.markdown("✦  AI Assistant")
    st.markdown("◈  Research")
    st.markdown("◇  Creative Studio")

    st.caption(
        "Research and Creative Studio are workspace "
        "sections planned for future integration."
    )

    st.divider()

    if st.button(
        "Clear current conversation",
        use_container_width=True
    ):
        st.session_state.chats[
            st.session_state.active_chat
        ] = []
        st.rerun()

    current_messages = st.session_state.chats[
        st.session_state.active_chat
    ]

    export_text = "\n\n".join(
        f'{m["role"].upper()}: {m["content"]}'
        for m in current_messages
    )

    st.download_button(
        "↓  Export conversation",
        data=export_text or "No messages yet.",
        file_name="ender_conversation.txt",
        mime="text/plain",
        use_container_width=True
    )

    st.divider()

    st.caption("MODEL")
    st.markdown("**Gemini 2.5 Flash**")

    if client:
        st.caption("● AI connection configured")
    else:
        st.caption("○ AI connection needs setup")

    st.caption("ENDER BOT V3.0")


# ==========================================
# MAIN WORKSPACE
# ==========================================

st.markdown("""
<div class="ender-hero">

    <div class="ender-tag">
        YOUR PERSONAL AI INTELLIGENCE
    </div>

    <h2>Welcome to ENDER BOT ✦</h2>

    <p>
        Think freely. Explore ideas. Solve problems.
        Your intelligent workspace starts here.
    </p>

</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns([3, 1])

with col1:
    st.markdown("### AI Assistant")
    st.caption("Ask anything. ENDER is ready to help.")

with col2:
    st.caption("● WORKSPACE ACTIVE")

st.divider()


# ==========================================
# CHAT DISPLAY
# ==========================================

messages = st.session_state.chats[
    st.session_state.active_chat
]

for message in messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# CHAT ENGINE
# ==========================================

prompt = st.chat_input(
    "Message ENDER... Ask anything."
)

if prompt:

    messages = st.session_state.chats[
        st.session_state.active_chat
    ]

    messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        if not client:

            answer = (
                "ENDER cannot connect yet. "
                + str(api_error)
            )

            st.error(answer)

        else:

            with st.spinner("ENDER is thinking..."):

                transcript = SYSTEM_PROMPT + "\n\n"

                for item in messages[-20:]:

                    role = (
                        "User"
                        if item["role"] == "user"
                        else "ENDER"
                    )

                    transcript += (
                        f"{role}: {item['content']}\n\n"
                    )

                answer = None

                for attempt in range(2):

                    try:

                        response = client.models.generate_content(
                            model=MODEL,
                            contents=transcript
                        )

                        answer = (
                            response.text
                            or "I couldn't generate a text response."
                        )

                        break

                    except Exception as error:

                        error_text = str(error)

                        temporary = (
                            "503" in error_text
                            or "UNAVAILABLE" in error_text.upper()
                        )

                        if temporary and attempt == 0:
                            time.sleep(2)
                            continue

                        if temporary:
                            answer = (
                                "Gemini is temporarily busy. "
                                "Please try again shortly."
                            )

                        elif "429" in error_text:
                            answer = (
                                "The Gemini API usage limit "
                                "has been reached. Please check "
                                "your API quota and try later."
                            )

                        else:
                            answer = (
                                "I couldn't complete that request. "
                                "Please check your API setup. "
                                f"\n\nTechnical details: {error_text[:500]}"
                            )

                        break

            st.markdown(answer)

    messages.append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()


# ==========================================
# API CONFIGURATION NOTICE
# ==========================================

if not client:

    st.warning(
        "AI connection is not configured. "
        "Check your GEMINI_API_KEY in Streamlit secrets."
    )


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        color:#71819e;
        font-size:11px;
        padding:12px;
    ">
        ✦ ENDER BOT · YOUR INTELLIGENCE WORKSPACE
        <br>
        THINK. RESEARCH. CREATE. EXECUTE.
    </div>
    """,
    unsafe_allow_html=True
)
