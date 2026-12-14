
import os
import re
import json
import base64
import time
import io
import urllib.request
import urllib.error

import streamlit as st
from dotenv import load_dotenv
from google import genai
from PIL import Image
from streamlit_mic_recorder import speech_to_text


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

st.set_page_config(
    page_title="QYRON AI",
    page_icon="🤖",
    layout="wide"
)

def get_secret(name):
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name)


GEMINI_API_KEY = get_secret("GEMINI_API_KEY")
CLOUDFLARE_API_TOKEN = get_secret("CLOUDFLARE_API_TOKEN")
CLOUDFLARE_ACCOUNT_ID = get_secret("CLOUDFLARE_ACCOUNT_ID")

MODEL = "gemini-3.5-flash-lite"


# ==========================================
# 2. SESSION STATE
# ==========================================

defaults = {
    "messages": [],
    "tool_mode": "Chat",
    "uploaded_image_bytes": None,
    "generated_image": None,
    "last_voice": "",
    "voice_version": 0,
    "pending_prompt": None,
    "composer_text": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# 3. CREATOR IDENTITY
# ==========================================

def is_creator_question(prompt):

    text = prompt.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = " ".join(text.split())

    patterns = [
        r"who made you",
        r"who has made you",
        r"who created you",
        r"who is your creator",
        r"who developed you",
        r"who built you",
        r"who is your maker",
        r"who is behind you",
        r"who owns you",
        r"who is your founder",
        r"who is your developer",
        r"who is your owner"
    ]

    return any(re.search(p, text) for p in patterns)


# ==========================================
# 4. FUTURISTIC DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background:
      radial-gradient(ellipse at 15% 5%, #21103d 0%, transparent 35%),
      radial-gradient(ellipse at 90% 90%, #081b35 0%, transparent 40%),
      #050509;
    color: #f5f5ff;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 950px;
    padding-top: 1.5rem;
    padding-bottom: 5rem;
}

#MainMenu, footer {
    visibility: hidden;
}

.qyron-logo {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 13px;
    margin: 10px auto 5px;
}

.qyron-symbol {
    width: 48px;
    height: 48px;
    display: flex;
    justify-content: center;
    align-items: center;
    border-radius: 15px;
    font-size: 28px;
    font-weight: 900;
    color: white;
    background: linear-gradient(135deg, #a855f7, #2563eb);
    box-shadow: 0 0 25px #7138c880;
}

.qyron-word {
    font-size: 36px;
    font-weight: 900;
    letter-spacing: 5px;
    background: linear-gradient(90deg, #c084fc, #60a5fa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.qyron-tagline {
    text-align: center;
    color: #8585a5;
    font-size: 11px;
    letter-spacing: 3px;
    margin-bottom: 8px;
}

.qyron-creator {
    text-align: center;
    color: #a99ac7;
    font-size: 12px;
    margin-bottom: 35px;
}

.welcome {
    text-align: center;
    padding: 75px 0 45px;
}

.welcome h1 {
    color: white;
    font-size: 34px;
}

.welcome p {
    color: #9999b5;
}

div[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.035);
    border: 1px solid rgba(153,100,230,0.18);
    border-radius: 18px;
    padding: 16px;
    margin-bottom: 14px;
}

.stButton button {
    background: linear-gradient(100deg, #7c3aed, #2563eb);
    color: white;
    border: none;
    border-radius: 13px;
    font-weight: 600;
    min-height: 42px;
}

div[data-testid="stPopover"] button {
    background: #151020;
    border: 1px solid #6841a5;
    color: white;
    border-radius: 13px;
    min-height: 42px;
}

div[data-testid="stFileUploader"] {
    background: #10101a;
    border: 1px dashed #6841a5;
    border-radius: 12px;
    padding: 10px;
}

div[data-testid="stTextInput"] input {
    background: #10101a;
    color: white;
    border: 1px solid #6841a5;
    border-radius: 13px;
    min-height: 42px;
}

h1, h2, h3 {
    color: white !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 5. GEMINI CLIENT
# ==========================================

@st.cache_resource
def get_client(api_key):
    return genai.Client(api_key=api_key)


# ==========================================
# 6. CHAT FUNCTION
# ==========================================

def ask_qyron(prompt, image=None):

    if is_creator_question(prompt):
        answer = "Yasharth Baranwal."

    else:

        if not GEMINI_API_KEY:
            st.error("Gemini API key is missing.")
            return False

        try:

            client = get_client(GEMINI_API_KEY)

            conversation = ""

            for msg in st.session_state.messages[-12:]:
                conversation += (
                    msg["role"].upper()
                    + ": "
                    + msg["content"]
                    + "\n"
                )

            full_prompt = (
                "You are QYRON, a helpful and intelligent AI assistant. "
                "Your creator is Yasharth Baranwal. "
                "If asked who made, created, developed or built you, "
                "answer exactly: Yasharth Baranwal. "
                "Answer other questions clearly and naturally.\n\n"
                + conversation
                + "USER: "
                + prompt
            )

            contents = [full_prompt]

            if image is not None:
                contents.append(image)

            response = None

            # Retry temporary server overload errors
            for attempt in range(3):

                try:
                    with st.spinner("QYRON is thinking..."):

                        response = client.models.generate_content(
                            model=MODEL,
                            contents=contents
                        )

                    break

                except Exception as error:

                    if "503" in str(error) and attempt < 2:
                        time.sleep(2 * (attempt + 1))
                    else:
                        raise error

            answer = response.text if response else None

            if not answer:
                answer = "I couldn't generate a response. Please try again."

        except Exception as error:
            st.error("QYRON error: " + str(error))
            return False

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    return True


# ==========================================
# 7. IMAGE GENERATION
# ==========================================

def generate_image(prompt):

    if not CLOUDFLARE_API_TOKEN or not CLOUDFLARE_ACCOUNT_ID:
        raise ValueError("Cloudflare credentials are missing.")

    url = (
        "https://api.cloudflare.com/client/v4/accounts/"
        + CLOUDFLARE_ACCOUNT_ID
        + "/ai/run/@cf/black-forest-labs/flux-1-schnell"
    )

    payload = json.dumps({
        "prompt": prompt,
        "steps": 4
    }).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": "Bearer " + CLOUDFLARE_API_TOKEN,
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:

        with urllib.request.urlopen(request, timeout=120) as response:
            data = response.read()
            content_type = response.headers.get("Content-Type", "")

        if "image/" in content_type:
            return data

        result = json.loads(data.decode("utf-8"))

        if not result.get("success"):
            raise RuntimeError(str(result.get("errors")))

        return base64.b64decode(result["result"]["image"])

    except urllib.error.HTTPError as error:

        details = error.read().decode("utf-8", errors="replace")

        raise RuntimeError(
            f"Cloudflare error {error.code}: {details}"
        )


# ==========================================
# 8. MESSAGE QUEUE
# ==========================================

def queue_message():

    value = st.session_state.composer_text.strip()

    if value:
        st.session_state.pending_prompt = value
        st.session_state.composer_text = ""


# ==========================================
# 9. SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## ✦ QYRON AI")
    st.caption("Your personal AI assistant")

    st.divider()

    if st.button("＋ New Chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.generated_image = None
        st.session_state.uploaded_image_bytes = None
        st.session_state.tool_mode = "Chat"
        st.session_state.pending_prompt = None

        st.rerun()

    st.markdown("### Features")
    st.write("💬 AI Conversations")
    st.write("🖼️ Image Understanding")
    st.write("🎨 Image Generation")
    st.write("🎤 Voice Assistant")

    st.divider()

    st.caption("Created by Yasharth Baranwal")


# ==========================================
# 10. LOGO
# ==========================================

st.markdown("""
<div class="qyron-logo">
    <div class="qyron-symbol">Q</div>
    <div class="qyron-word">QYRON</div>
</div>

<div class="qyron-tagline">
    INTELLIGENCE. REIMAGINED.
</div>

<div class="qyron-creator">
    Created by Yasharth Baranwal
</div>
""", unsafe_allow_html=True)


if not st.session_state.messages:

    st.markdown("""
    <div class="welcome">
        <h1>What can I help you with?</h1>
        <p>Ask anything. Create anything. Explore with QYRON.</p>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# 11. CHAT HISTORY
# ==========================================

for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# ==========================================
# 12. GENERATED IMAGE DISPLAY
# ==========================================

if st.session_state.generated_image:

    st.image(
        st.session_state.generated_image,
        caption="Created by QYRON AI",
        use_container_width=True
    )

    st.download_button(
        "⬇️ Download Image",
        data=st.session_state.generated_image,
        file_name="qyron_image.png",
        mime="image/png"
    )


# ==========================================
# 13. SINGLE COMPOSER
# ==========================================

st.markdown("---")

plus_col, input_col, mic_col, send_col = st.columns(
    [0.85, 6.2, 1.05, 1.05],
    vertical_alignment="bottom"
)


# PLUS MENU

with plus_col:

    with st.popover("＋"):

        st.markdown("### QYRON Tools")

        st.markdown("**Upload Image**")

        uploaded = st.file_uploader(
            "Choose an image",
            type=["png", "jpg", "jpeg", "webp"],
            key="qyron_upload"
        )

        if uploaded is not None:

            st.session_state.uploaded_image_bytes = uploaded.getvalue()

            st.success("Image attached!")

            st.image(
                st.session_state.uploaded_image_bytes,
                width=180
            )

        elif st.session_state.uploaded_image_bytes is not None:

            st.success("An image is attached to your message.")

        st.divider()

        st.markdown("**Image Generation**")

        if st.button("🎨 Generate Image", use_container_width=True):

            st.session_state.tool_mode = "Image"
            st.rerun()

        if st.session_state.tool_mode == "Image":

            st.info("Image generation mode is active.")

            if st.button("Cancel Image Mode", use_container_width=True):

                st.session_state.tool_mode = "Chat"
                st.rerun()


# MESSAGE BOX

if st.session_state.tool_mode == "Image":
    placeholder = "Describe the image you want to create..."
else:
    placeholder = "Message QYRON AI..."


with input_col:

    st.text_input(
        "Message",
        placeholder=placeholder,
        label_visibility="collapsed",
        key="composer_text",
        on_change=queue_message
    )


# MICROPHONE

with mic_col:

    voice_text = speech_to_text(
        language="en",
        start_prompt="🎤",
        stop_prompt="⏹️",
        just_once=True,
        key=f"qyron_mic_{st.session_state.voice_version}"
    )

    if voice_text and voice_text != st.session_state.last_voice:

        st.session_state.last_voice = voice_text
        st.session_state.pending_prompt = voice_text
        st.session_state.voice_version += 1


# SEND BUTTON

with send_col:

    st.button(
        "➤",
        use_container_width=True,
        on_click=queue_message
    )


# ==========================================
# 14. PROCESS MESSAGE
# ==========================================

pending = st.session_state.pending_prompt

if pending:

    st.session_state.pending_prompt = None

    if st.session_state.tool_mode == "Image":

        try:

            with st.spinner("QYRON is creating your image..."):

                st.session_state.generated_image = generate_image(
                    pending
                )

            st.session_state.tool_mode = "Chat"
            st.rerun()

        except Exception as error:

            st.error("Image generation error: " + str(error))

    else:

        image = None

        if st.session_state.uploaded_image_bytes:

            image = Image.open(
                io.BytesIO(st.session_state.uploaded_image_bytes)
            ).convert("RGB")

        success = ask_qyron(pending, image)

        if success:
            st.rerun()

