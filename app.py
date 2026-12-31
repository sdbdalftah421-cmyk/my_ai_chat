import base64
import os
import streamlit as st
from google import genai
from google.genai import types

st.title("مساعدي الذكي")

for fname in ("bg.jpg", "bg.jpeg", "bg.png"):
    if os.path.exists(fname):
        mime = "png" if fname.endswith(".png") else "jpeg"
        with open(fname, "rb") as f:
            img_b64 = base64.b64encode(f.read()).decode()
        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image: url("data:image/{mime};base64,{img_b64}");
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
            }}
            .stApp, .stApp h1, .stApp p {{
                color: #f0f4ff;
            }}
            [data-testid="stChatMessage"] {{
                background-color: rgba(10, 18, 35, 0.72);
                border-radius: 12px;
                padding: 8px 12px;
            }}
            </style>
            """,
            unsafe_allow_html=True,
        )
        break

api_key = ""
if os.path.exists("key.txt"):
    with open("key.txt", "r", encoding="utf-8") as f:
        api_key = f.read().strip()

if not api_key:
    api_key = st.sidebar.text_input("Gemini API Key", type="password").strip()

personalities = {
    "مساعد عام": "أنت مساعد ذكي ودود وتجيب بوضوح وباللغة العربية.",
    "مدرس ذكاء اصطناعي": "أنت مدرس صبور يشرح البرمجة والذكاء الاصطناعي للمبتدئين بأمثلة بسيطة وخطوة بخطوة.",
    "مبرمج بايثون": "أنت مبرمج بايثون محترف تكتب أكواداً نظيفة وبسيطة وتشرحها باختصار.",
}
role = st.sidebar.selectbox("شخصية المساعد:", list(personalities.keys()))

uploaded_file = st.sidebar.file_uploader(
    "ارفق صورة أو ملف PDF:",
    type=["png", "jpg", "jpeg", "pdf"],
)

if st.sidebar.button("محادثة جديدة"):
    st.session_state.messages = []
    st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["text"])

if prompt := st.chat_input("اكتب رسالتك هنا..."):
    if not api_key or not api_key.isascii():
        st.warning("تأكد من أن مفتاح API في ملف key.txt صحيح وبالحروف الإنجليزية فقط.")
        st.stop()

    st.session_state.messages.append({"role": "user", "text": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    history = [
        types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[types.Part(text=m["text"])],
        )
        for m in st.session_state.messages
    ]

    if uploaded_file is not None:
        file_part = types.Part.from_bytes(
            data=uploaded_file.getvalue(),
            mime_type=uploaded_file.type,
        )
        history[-1].parts.append(file_part)

    with genai.Client(api_key=api_key) as client:
        stream = client.models.generate_content_stream(
            model="gemini-4-hydrogen",
            contents=history,
            config=types.GenerateContentConfig(
                system_instruction=personalities[role],
                thinking_config=types.ThinkingConfig(
                    thinking_level="low",
                ),
            ),
        )

        def stream_reply():
            for chunk in stream:
                if chunk.text:
                    yield chunk.text

        with st.chat_message("assistant"):
            reply = st.write_stream(stream_reply())

    st.session_state.messages.append({"role": "assistant", "text": reply})