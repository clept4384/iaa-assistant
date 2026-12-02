import os
import streamlit as st
import anthropic

MODEL = "claude-sonnet-5-5"  # fast and cheap; change to claude-sonnet-5-5 for smarter answers

here = os.path.dirname(os.path.abspath(__file__))
INFO = open(os.path.join(here, "school_info.txt"), encoding="utf-8").read()
RULES = open(os.path.join(here, "rules.txt"), encoding="utf-8").read()
SYSTEM_PROMPT = RULES + "\n\n" + INFO + "\n\n" + open(os.path.join(here, "core_handbooks.txt"), encoding="utf-8").read()

import json, re, math
HB = json.load(open(os.path.join(here, "handbooks.json"), encoding="utf-8"))
STOP = set("the a an is are am i me my to of in on at for and or can do does what when where who how much many be it this that with you your we our will if there their they from as by not have has any about".split())
SYN = {"phone": ["mobile", "phones"], "late": ["lateness", "tardy", "punctuality"], "shoes": ["footwear", "shoe"], "crocs": ["clogs"], "food": ["lunch", "cafeteria"], "absent": ["absence", "absences"], "exam": ["examination", "exams", "assessment"], "detention": ["infraction"], "points": ["infraction"]}
def toks(s): return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 1]
TL = [toks(c["t"]) for c in HB]; N = len(HB); AV = sum(map(len, TL)) / N
TF = []
DF = {}
for t in TL:
    m = {}
    for w in t: m[w] = m.get(w, 0) + 1
    TF.append(m)
    for w in m: DF[w] = DF.get(w, 0) + 1
def search(q, k=6):
    q2 = toks(q); qt = set(q2 + [s for w in q2 for s in SYN.get(w, [])])
    scores = []
    for i, c in enumerate(HB):
        L = len(TL[i]); s = 0
        for w in qt:
            f = TF[i].get(w, 0)
            if f: s += math.log(1 + N / DF[w]) * f * 2.2 / (f + 1.2 * (0.25 + 0.75 * L / AV))
        low = c["t"].lower()
        for a, b in zip(q2, q2[1:]):
            if a + " " + b in low: s += 4
        if s > 0: scores.append((s, i))
    return [HB[i] for s, i in sorted(scores, reverse=True)[:k]]

st.set_page_config(page_title="IAA Assistant", page_icon="🎓", layout="wide")

st.markdown("""
<style>
@import url("https://fonts.googleapis.com/css2?family=Josefin+Sans:wght@300;400;600;700&display=swap");
html, body, .stApp, button, input, textarea, p, div, h1, h2, h3, .stMarkdown span { font-family: 'Josefin Sans', sans-serif !important; }
[data-testid="stIconMaterial"], .material-symbols-rounded { font-family: 'Material Symbols Rounded' !important; }
.stApp { background: #08164A; overflow-x:hidden; }
header[data-testid="stHeader"] { display:none; }
.block-container { padding-top: 0 !important; max-width: 920px; }
.iaa-nav { position:sticky; top:0; z-index:50; width:100vw; margin-left:calc(50% - 50vw); box-sizing:border-box; padding:14px max(16px, calc(50vw - 460px)); background:rgba(10,16,69,.92);
  border-bottom:1px solid rgba(255,255,255,.12); display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; }
.iaa-brand { display:flex; align-items:center; gap:12px; }
.iaa-badge { width:44px; height:44px; border-radius:50%; border:2px solid #F1BC57; color:#F1BC57; display:flex;
  align-items:center; justify-content:center; font-weight:700; font-size:.85rem; letter-spacing:1px; }
.iaa-brand-text { color:#fff; font-size:.95rem; font-weight:600; letter-spacing:.08em; text-transform:uppercase; line-height:1.2; }
.iaa-links { display:flex; gap:8px; flex-wrap:wrap; }
.iaa-links a { color:#fff !important; text-decoration:none !important; border:1px solid rgba(255,255,255,.7); border-radius:999px;
  padding:7px 16px; font-size:.9rem; transition:.2s; }
.iaa-links a:hover { background:#F1BC57; border-color:#F1BC57; color:#08164A !important; }
.iaa-hero { text-align:center; padding:56px 0 34px; }
.iaa-kicker { color:#F1BC57; letter-spacing:.25em; font-size:.85rem; text-transform:uppercase; }
.iaa-hero h1 { color:#fff; font-size:2.6rem; font-weight:700; margin:10px 0 6px; line-height:1.1; }
.iaa-hero h1 span { color:#F1BC57; }
.iaa-hero p { color:rgba(255,255,255,.75); font-size:1.05rem; margin:0; }
.iaa-rule { width:70px; height:3px; background:#F1BC57; margin:18px auto 0; border-radius:2px; }
.stButton > button { background:transparent; color:#fff; border:1px solid #F1BC57; border-radius:999px; padding:10px 14px; }
.stButton > button:hover { background:#F1BC57; color:#08164A; border-color:#F1BC57; }
[data-testid="stChatMessage"] { background: rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,.08); border-radius:16px; }
[data-testid="stChatInput"] { border-color:#F1BC57 !important; }
[data-testid="stChatInput"] textarea { color:#fff; }
.iaa-foot { color:rgba(255,255,255,.55); font-size:.8rem; text-align:center; margin:36px 0 90px; letter-spacing:.04em; }
</style>
<div class="iaa-nav">
  <div class="iaa-brand"><div class="iaa-badge">IAA</div>
  <div class="iaa-brand-text">The International Academy<br>Amman</div></div>
  <div class="iaa-links">
    <a href="https://www.iaa.edu.jo/" target="_blank">Home</a>
    <a href="https://www.iaa.edu.jo/calendar" target="_blank">Calendar</a>
    <a href="https://www.iaa.edu.jo/admissions/Application-Form" target="_blank">Apply Now</a>
    <a href="https://www.iaa.edu.jo/contactus" target="_blank">Contact Us</a>
  </div>
</div>
<div class="iaa-hero">
  <div class="iaa-kicker">Learners of Today &middot; Leaders of Tomorrow</div>
  <h1>Ask <span>IAA</span></h1>
  <p>Your AI guide to programmes, admissions, fees and school life. English or Arabic.</p>
  <div class="iaa-rule"></div>
</div>
""", unsafe_allow_html=True)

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
    st.chat_message(m["role"], avatar="🧑" if m["role"] == "user" else "🎓").write(m["content"])

prompt = st.chat_input("Ask anything about IAA") or clicked
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user", avatar="🧑").write(prompt)
    with st.chat_message("assistant", avatar="🎓"):
        try:
            with client.messages.stream(
                model=MODEL,
                max_tokens=800,
                system=SYSTEM_PROMPT + "\n\nMYP/DP GUIDE EXCERPTS FOR THIS QUESTION:\n" + "\n---\n".join("[" + c["s"] + "]\n" + c["t"] for c in search(" ".join(m["content"] for m in st.session_state.messages[-3:] if m["role"] == "user"))),
                messages=st.session_state.messages[-20:],
            ) as stream:
                reply = st.write_stream(stream.text_stream)
        except Exception as e:
            reply = "Sorry, something went wrong. (" + type(e).__name__ + ": " + str(e)[:300] + ")"
            st.error(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})

st.markdown('<div class="iaa-foot">Student-built AI assistant for IAA information.</div>', unsafe_allow_html=True)
