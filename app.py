
import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
from streamlit_mic_recorder import speech_to_text

# --------------------------------
# CONFIGURATION
# --------------------------------

load_dotenv()

st.set_page_config(
    page_title="QYRON AI",
    page_icon="🤖",
    layout="centered"
)

# --------------------------------
# FUTURISTIC BACKGROUND & CSS
# --------------------------------

st.markdown("""
<style>

/* Main background */
.stApp {
    background:
        radial-gradient(ellipse at 15% 15%,
        rgba(0, 110, 255, 0.18), transparent 45%),
        radial-gradient(ellipse at 85% 75%,
        rgba(0, 210, 255, 0.12), transparent 40%),
        linear-gradient(135deg,
        #030712 0%, #071426 50%, #020617 100%);

    color: #EAF6FF;
}

/* Animated background glow */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;

    background:
        radial-gradient(circle at 50% 50%,
        rgba(0, 160, 255, 0.09), transparent 55%);

    animation: ambientGlow 7s ease-in-out infinite alternate;
}

@keyframes ambientGlow {
    from {
        opacity: 0.35;
        transform: scale(0.95);
    }
    to {
        opacity: 1;
        transform: scale(1.12);
    }
}

/* Main content */
.block-container {
    max-width: 850px;
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    position: relative;
    z-index: 1;
}

/* Headings */
h1 {
    color: #69D9FF !important;
    text-align: center;
    font-weight: 800 !important;
    letter-spacing: 5px;
    text-shadow: 0 0 15px rgba(0, 180, 255, 0.7);
}

h2, h3 {
    color: #B8E8FF !important;
}

/* Normal text */
p, label {
    color: #D4E9FA !important;
}

/* Caption */
.stCaption {
    text-align: center;
    color: #66BFFF !important;
    letter-spacing: 2px;
}

/* Chat message panels */
[data-testid="stChatMessage"] {
    background: rgba(9, 27, 49, 0.72);
    border: 1px solid rgba(0, 180, 255, 0.24);
    border-radius: 16px;
    padding: 14px;
    margin-bottom: 12px;
    box-shadow: 0 0 18px rgba(0, 120, 255, 0.08);
    backdrop-filter: blur(12px);
}

/* Input box */
[data-testid="stTextInput"] input {
    background: rgba(8, 22, 40, 0.95) !important;
    color: white !important;
    border: 1px solid #087DBA !important;
    border-radius: 14px !important;
    min-height: 48px;
}

[data-testid="stTextInput"] input:focus {
    border: 1px solid #36CFFF !important;
    box-shadow: 0 0 15px rgba(0, 190, 255, 0.4) !important;
}

/* Buttons */
.stButton button {
    background: linear-gradient(135deg, #087DBA, #064E9A);
    color: white !important;
    border: 1px solid #38CFFF;
    border-radius: 12px;
    min-height: 45px;
    font-weight: bold;
    box-shadow: 0 0 12px rgba(0, 160, 255, 0.25);
    transition: all 0.25s ease;
}

.stButton button:hover {
    background: linear-gradient(135deg, #00AEEF, #0756B5);
    box-shadow: 0 0 22px rgba(0, 190, 255, 0.65);
    transform: translateY(-2px);
}

/* Divider */
hr {
    border-color: rgba(0, 180, 255, 0.25) !important;
}

/* Status panel */
.qyron-status {
    background: rgba(0, 120, 200, 0.10);
    border: 1px solid rgba(0, 190, 255, 0.35);
    padding: 12px;
    border-radius: 12px;
    text-align: center;
    color: #58D9FF;
    letter-spacing: 2px;
    font-size: 12px;
    margin: 18px 0 25px 0;
    box-shadow: 0 0 15px rgba(0, 150, 255, 0.10);
}

/* Hide Streamlit branding */
#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------
# QYRON HEADER
# --------------------------------

st.title("QYRON AI")

st.markdown(
    '<div class="qyron-status">'
    '● SYSTEM ONLINE &nbsp; | &nbsp; '
    'ARTIFICIAL INTELLIGENCE ACTIVE'
    '</div>',
    unsafe_allow_html=True
)

st.caption("YOUR PERSONAL INTELLIGENCE SYSTEM")


# --------------------------------
# API CONNECTION
# --------------------------------

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Gemini API key not found. Check your .env file.")
    st.stop()


# --------------------------------
# SESSION STATE
# --------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "mic_version" not in st.session_state:
    st.session_state.mic_version = 0


# --------------------------------
# GEMINI AI FUNCTION
# --------------------------------

def send_message(prompt):

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    try:
        client = genai.Client(api_key=api_key)

        conversation = []

        for message in st.session_state.messages:
            role = (
                "model"
                if message["role"] == "assistant"
                else "user"
            )

            conversation.append({
                "role": role,
                "parts": [{"text": message["content"]}]
            })

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=conversation
        )

        answer = response.text or "I couldn't generate a response."

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

        client.close()

    except Exception as e:

        st.session_state.messages.append({
            "role": "assistant",
            "content": f"AI connection error: {e}"
        })


# --------------------------------
# TEXT SUBMISSION
# --------------------------------

def submit_text():

    prompt = st.session_state.chat_input.strip()

    if prompt:
        send_message(prompt)
        st.session_state.chat_input = ""


# --------------------------------
# CHAT HISTORY
# --------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# --------------------------------
# INPUT SECTION
# --------------------------------

st.divider()

text_col, mic_col, send_col = st.columns([8, 1, 1])

with text_col:

    st.text_input(
        "Message",
        placeholder="Ask QYRON anything...",
        label_visibility="collapsed",
        key="chat_input",
        on_change=submit_text
    )


with mic_col:

    voice_text = speech_to_text(
        language="en",
        start_prompt="🎤",
        stop_prompt="⏹️",
        just_once=True,
        key=f"qyron_mic_{st.session_state.mic_version}"
    )


with send_col:

    st.button(
        "➤",
        on_click=submit_text,
        use_container_width=True
    )


# --------------------------------
# VOICE SUBMISSION
# --------------------------------

if voice_text:

    send_message(voice_text)

    st.session_state.mic_version += 1

    st.rerun()


# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.markdown(
    '<p style="text-align:center; color:#4C91B8;'
    'font-size:12px; letter-spacing:2px;">'
    'QYRON AI &nbsp; • &nbsp; NEXT GENERATION INTELLIGENCE'
    '</p>',
    unsafe_allow_html=True
)
