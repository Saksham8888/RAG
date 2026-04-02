import os
from agno.agent import Agent
from agno.run.agent import RunOutput
from agno.models.groq import Groq
from agno.tools.firecrawl import FirecrawlTools
from gtts import gTTS
import streamlit as st
import tempfile
 
# Streamlit Setup
st.set_page_config(page_title="📰 ➡️ 🎙️ Blog to Podcast", page_icon="🎙️")
 
# --- Styling ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@300;400;500&display=swap');
 
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        background-color: #0e0e11;
        color: #f0efe9;
    }
    .stApp { background-color: #0e0e11; }
 
    h1 {
        font-family: 'Syne', sans-serif;
        font-size: 2.4rem;
        background: linear-gradient(90deg, #f5a623, #f97316);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        color: #888;
        font-size: 0.95rem;
        margin-bottom: 2rem;
    }
    .stTextInput > div > div > input {
        background-color: #1a1a1f;
        border: 1px solid #2e2e38;
        border-radius: 10px;
        color: #f0efe9;
        padding: 0.6rem 1rem;
    }
    .stTextInput > div > div > input:focus {
        border-color: #f97316;
        box-shadow: 0 0 0 2px rgba(249,115,22,0.2);
    }
    .stButton > button {
        background: linear-gradient(135deg, #f5a623, #f97316);
        color: #0e0e11;
        font-family: 'Syne', sans-serif;
        font-weight: 700;
        font-size: 1rem;
        border: none;
        border-radius: 10px;
        padding: 0.65rem 1.8rem;
        transition: all 0.2s ease;
        width: 100%;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(249,115,22,0.35);
    }
    .stButton > button:disabled {
        background: #2e2e38;
        color: #555;
    }
    .info-box {
        background: #1a1a1f;
        border-left: 3px solid #f97316;
        border-radius: 8px;
        padding: 0.9rem 1.2rem;
        margin: 1rem 0;
        font-size: 0.88rem;
        color: #aaa;
    }
    .info-box strong { color: #f5a623; }
    .badge {
        display: inline-block;
        background: #1a1a1f;
        border: 1px solid #2e2e38;
        border-radius: 20px;
        padding: 0.2rem 0.7rem;
        font-size: 0.75rem;
        color: #f5a623;
        margin: 0.2rem;
    }
    </style>
""", unsafe_allow_html=True)
 
# --- Header ---
st.markdown("<h1>Blog → Podcast</h1>", unsafe_allow_html=True)
st.markdown('<p class="subtitle">Turn any blog post into a listenable podcast — 100% free & open source</p>', unsafe_allow_html=True)
 
st.markdown("""
<div style="margin-bottom:1.5rem;">
    <span class="badge">🤖 Groq LLM (Free)</span>
    <span class="badge">🔥 Firecrawl (Scraper)</span>
    <span class="badge">🔊 gTTS (Free TTS)</span>
</div>
""", unsafe_allow_html=True)
 
# --- Sidebar ---
st.sidebar.markdown("### 🔑 API Keys")
st.sidebar.markdown('<p style="font-size:0.8rem;color:#888;">Both are free to get!</p>', unsafe_allow_html=True)
 
groq_key = st.sidebar.text_input("Groq API Key", type="password", placeholder="gsk_...")
firecrawl_key = st.sidebar.text_input("Firecrawl API Key", type="password", placeholder="fc-...")
 
st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style="font-size:0.78rem; color:#666; line-height:1.6;">
    <b style="color:#f5a623;">Get free keys:</b><br>
    🔗 <a href="https://console.groq.com" target="_blank" style="color:#f97316;">console.groq.com</a><br>
    🔗 <a href="https://firecrawl.dev" target="_blank" style="color:#f97316;">firecrawl.dev</a>
</div>
""", unsafe_allow_html=True)
 
# TTS Language
st.sidebar.markdown("---")
st.sidebar.markdown("### 🌍 TTS Language")
lang = st.sidebar.selectbox("gTTS Language", ["en", "hi", "fr", "de", "es", "ja", "zh"], index=0)
 
# --- Model selector ---
model_options = {
    "Llama 3.3 70B (Best)": "llama-3.3-70b-versatile",
    "Llama 3.1 8B (Fast)": "llama-3.1-8b-instant",
    "Mixtral 8x7B": "mixtral-8x7b-32768",
    "Llama 3 70B": "llama3-70b-8192",
}
selected_model_label = st.selectbox("🧠 Choose Groq Model", list(model_options.keys()))
selected_model = model_options[selected_model_label]
 
# --- URL Input ---
url = st.text_input("📎 Enter Blog URL", placeholder="https://example.com/some-blog-post")
 
# --- Info Box ---
st.markdown("""
<div class="info-box">
    <strong>How it works:</strong> Groq scrapes & summarizes your blog using a free LLM,
    then Google TTS converts it to audio — no paid APIs needed.
</div>
""", unsafe_allow_html=True)
 
# --- Generate ---
keys_ready = all([groq_key, firecrawl_key])
if not keys_ready:
    st.info("👈 Add your free API keys in the sidebar to get started.")
 
if st.button("🎙️ Generate Podcast", disabled=not keys_ready):
    if not url.strip():
        st.warning("Please enter a blog URL.")
    else:
        with st.spinner("Scraping blog and generating podcast script..."):
            try:
                os.environ["GROQ_API_KEY"] = groq_key
                os.environ["FIRECRAWL_API_KEY"] = firecrawl_key
 
                agent = Agent(
                    name="Podcast Script Writer",
                    model=Groq(id=selected_model),
                    tools=[FirecrawlTools()],
                    instructions=[
                        "Scrape the given blog URL and create a concise, engaging podcast script (max 2000 characters).",
                        "Write in a conversational, friendly tone as if speaking to a listener.",
                        "Start with a hook, cover the main points, and end with a closing remark.",
                        "Do NOT include stage directions, speaker labels, or markdown — just plain spoken text.",
                    ],
                )
 
                response: RunOutput = agent.run(
                    f"Scrape and create a podcast script from this blog: {url}"
                )
                summary = response.content if hasattr(response, "content") else str(response)
 
                if summary:
                    st.markdown("### 🎧 Your Podcast")
 
                    with st.spinner("Converting script to audio with gTTS..."):
                        tts = gTTS(text=summary, lang=lang, slow=False)
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
                            tts.save(tmp.name)
                            tmp_path = tmp.name
 
                    with open(tmp_path, "rb") as f:
                        audio_bytes = f.read()
 
                    st.success("Podcast ready! 🎉")
                    st.audio(audio_bytes, format="audio/mp3")
 
                    col1, col2 = st.columns(2)
                    with col1:
                        st.download_button(
                            "⬇️ Download MP3",
                            audio_bytes,
                            "podcast.mp3",
                            "audio/mp3",
                            use_container_width=True,
                        )
                    with col2:
                        st.download_button(
                            "📄 Download Script",
                            summary.encode(),
                            "podcast_script.txt",
                            "text/plain",
                            use_container_width=True,
                        )
 
                    with st.expander("📄 View Podcast Script"):
                        st.write(summary)
 
                    os.unlink(tmp_path)
                else:
                    st.error("Failed to generate podcast script. Try a different URL.")
 
            except Exception as e:
                st.error(f"Error: {e}")
                st.info("Make sure your API keys are correct and the URL is accessible.")