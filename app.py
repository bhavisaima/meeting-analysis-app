import streamlit as st
from openai import OpenAI
import tempfile
import json
import re

USERNAME = "group12"
PASSWORD = "group12"

def login():
    st.markdown("""
        <div style='text-align: center; padding: 20px;'>
            <h1 style='color:white;font-size:55px'>Meeting Effectiveness Evaluation</h1>
            <p style='color:gray;'>🔐 Please login to continue</p>
        </div>
    """, unsafe_allow_html=True)

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == USERNAME and password == PASSWORD:
            st.session_state["authenticated"] = True
            st.success("✅ Login successful")
            st.rerun()
        else:
            st.error("❌ Invalid username or password")


if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if not st.session_state["authenticated"]:
    login()
    st.stop()


client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

st.set_page_config(page_title="Decode Audio", layout="wide")

if st.button("🚪 Logout"):
    st.session_state["authenticated"] = False
    st.rerun()

st.markdown("""
<style>
.header-box {
    border: 2px solid #00ADB5;
    border-radius: 15px;
    padding: 25px;
    margin-bottom: 20px;
    text-align: center;
    background-color: #1c1f26;
    color: white;
}

.box {
    border: 1px solid #444;
    border-radius: 10px;
    padding: 15px;
    margin-bottom: 10px;
    background-color: #1c1f26;
    color: white;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="header-box">
    <h1>🎙️ Decode My Audio</h1>
    <p>Upload audio and extract smart insights</p>
</div>
""", unsafe_allow_html=True)

uploaded_file = st.file_uploader("Upload your audio file", type=["mp3", "wav"])

if uploaded_file is not None:
    st.audio(uploaded_file)

    if st.button("Transcribe & Analyze"):

        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
            tmp_file.write(uploaded_file.read())
            temp_path = tmp_file.name

        with open(temp_path, "rb") as audio_file:
            transcript_response = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file
            )

        transcript = transcript_response.text

        st.markdown(
            '<div class="box"><b>📝 Transcript</b><br><br>{}</div>'.format(transcript),
            unsafe_allow_html=True
        )

        prompt = """
Analyze this adidas shoe manufacturing:
1. decision
2. actions
3. unresolved_issues
4. sentiment
5. summary (short paragraph)
6. content_quality_score (1-5)

Return ONLY valid JSON.
"""

        response = client.chat.completions.create(
            model="ft:gpt-3.5-turbo-0125:machintell::DRCWLFGp",
            messages=[
                {"role": "user", "content": prompt + "\n\n" + transcript}
            ]
        )

        content = response.choices[0].message.content

        if not content:
            st.error("❌ Empty response from model")
            data = None
        else:
            try:
                data = json.loads(content)
            except json.JSONDecodeError:
                match = re.search(r"\{.*\}", content, re.DOTALL)
                if match:
                    data = json.loads(match.group())
                else:
                    st.error("❌ Could not parse JSON")
                    st.write(content)
                    data = None

        if data:
            st.subheader("📊 Analysis")

            st.markdown(
                '<div class="box"><b>📌 Decisions Made</b><br>{}</div>'.format(
                    data.get("decision", "N/A")
                ),
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="box"><b>📌 Actions Taken</b><br>{}</div>'.format(
                    data.get("actions", "N/A")
                ),
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="box"><b>📌 Unresolved Issues</b><br>{}</div>'.format(
                    data.get("unresolved_issues", "N/A")
                ),
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="box"><b>📌 Sentiment</b><br>{}</div>'.format(
                    data.get("sentiment", "N/A")
                ),
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="box"><b>📌 Content Quality Score</b><br>{}/5</div>'.format(
                    data.get("content_quality_score", 0)
                ),
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="box"><b>📌 Summary</b><br>{}</div>'.format(
                    data.get("summary", "N/A")
                ),
                unsafe_allow_html=True
            )