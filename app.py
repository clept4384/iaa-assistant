import os
import streamlit as st
import anthropic

MODEL = "claude-haiku-5-5"  # fast and cheap; change to claude-sonnet-5-5 for smarter answers

here = os.path.dirname(os.path.abspath(__file__))
INFO = open(os.path.join(here, "school_info.txt"), encoding="utf-8").read()
RULES = open(os.path.join(here, "rules.txt"), encoding="utf-8").read()
SYSTEM_PROMPT = RULES + "\n\n" + INFO

st.set_page_config(page_title="IAA Assistant", page_icon="🎓")

st.markdown("""
<style>
@import url("https://fonts.googleapis.com/css2?family=Josefin+Sans:wght@400;600;700&display=swap");
html, body, [class*="css"], .stApp, button, input, textarea, p, span, div { font-family: 'Josefin Sans', sans-serif !important; }
.stApp { background: #08164A; }
header[data-testid="stHeader"] { background: rgba(10,16,69,0.9); }
.iaa-top { display:flex; align-items:center; gap:14px; padding:14px 0 18px; border-bottom:1px solid rgba(241,188,87,.35); margin-bottom:18px; }
.iaa-badge { width:52px; height:52px; border-radius:50%; border:2px solid #F1BC57; color:#F1BC57;
  display:flex; align-items:center; justify-content:center; font-weight:700; letter-spacing:1px; }
.iaa-title { color:#fff; font-size:1.45rem; font-weight:700; line-height:1.15; }
.iaa-sub { color:#F1BC57; font-size:.95rem; letter-spacing:.06em; }
.stButton > button { background:transparent; color:#fff; border:1px solid #F1BC57; border-radius:999px; }
.stButton > button:hover { background:#F1BC57; color:#08164A; border-color:#F1BC57; }
[data-testid="stChatMessage"] { background: rgba(255,255,255,0.05); border-radius:14px; }
[data-testid="stChatInput"] textarea { color:#fff; }
.iaa-foot { color:rgba(255,255,255,.6); font-size:.8rem; text-align:center; margin-top:28px; }
</style>
<div class="iaa-top">
  <div class="iaa-badge">IAA</div>
  <div><div class="iaa-title">The International Academy &ndash; Amman</div>
  <div class="iaa-sub">LEARNERS OF TODAY, LEADERS OF TOMORROW</div></div>
</div>
""", unsafe_allow_html=True)
st.write("Hi! Ask me about programmes, admissions, fees, school life and more, in English or Arabic.")

# The API key lives in Streamlit's secrets, never in the code
try:
    api_key = st.secrets["ANTHROPIC_API_KEY"]
except Exception:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
if not api_key:
    st.error("The site isn't set up yet: add ANTHROPIC_API_KEY in the app's Secrets.")
    st.stop()
client = anthropic.Anthropic(api_key=api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

examples = ["What programmes does IAA offer?", "How much is Grade 10 for a new student?",
            "What time does school start?", "كيف أقدم طلب؟"]
clicked = None
if not st.session_state.messages:
    cols = st.columns(2)
    for i, ex in enumerate(examples):
        if cols[i % 2].button(ex, use_container_width=True):
            clicked = ex

for m in st.session_state.messages:
    st.chat_message(m["role"]).write(m["content"])

prompt = st.chat_input("Ask anything about IAA") or clicked
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)
    with st.chat_message("assistant"):
        try:
            with client.messages.stream(
                model=MODEL,
                max_tokens=800,
                system=SYSTEM_PROMPT,
                messages=st.session_state.messages[-20:],
            ) as stream:
                reply = st.write_stream(stream.text_stream)
        except Exception:
            reply = "Sorry, something went wrong. Please try again in a moment."
            st.error(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})

st.markdown('<div class="iaa-foot">Student-built AI assistant for IAA information.</div>', unsafe_allow_html=True)
