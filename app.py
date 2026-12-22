"""Odoo 20.0 Documentation RAG Assistant."""

import base64
import os
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

from rag_core import KnowledgeBase, make_llm, make_rewriter, answer_question, REFUSAL


# ---------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------
st.set_page_config(
    page_title="Odoo 20.0 | Documentation Assistant",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
VIDEO_PATH = BASE_DIR / "videos" / "odoo_hero.mp4"

SUGGESTIONS = [
    ("🏷️", "How do I add a discount on a quotation?"),
    ("📦", "How do I create a reordering rule?"),
    ("🚚", "How do I set up delivery in two steps?"),
    ("📅", "How do I request time off?"),
]


# ---------------------------------------------------------
# GLOBAL THEME
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        --bg: #10091c;
        --panel: #21142f;
        --panel2: #2b1b3d;
        --purple: #b45cff;
        --pink: #e879f9;
        --white: #f8f4ff;
        --muted: #c3b4d2;
        --border: rgba(210,145,255,.22);
    }

    html, body, [class*="css"] {
        font-family: Inter, Arial, sans-serif;
    }

    .stApp {
        background:
            radial-gradient(ellipse at 75% 0%, #35134e 0%, transparent 42%),
            linear-gradient(135deg, #10091c, #160b25 55%, #10091c);
        color: var(--white);
    }

    [data-testid="stHeader"] { background: transparent; }
    #MainMenu, footer, [data-testid="stDecoration"] { visibility: hidden; }

    .block-container {
        max-width: 1500px;
        padding-top: 1.25rem;
        padding-bottom: 3rem;
    }

    .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3 {
        color: var(--white);
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #32183f, #21112f 65%, #170c22);
        border-right: 1px solid var(--border);
    }
    [data-testid="stSidebar"] * { color: var(--white); }
    [data-testid="stSidebar"] hr { border-color: var(--border); }

    .sidebar-brand { padding: 10px 3px 18px; }
    .sidebar-logo {
        font-size: 42px;
        font-weight: 850;
        letter-spacing: -2.5px;
        margin-bottom: 22px;
        color: #fff;
    }
    .sidebar-logo span { color: #d88aff; }
    .sidebar-heading {
        font-size: 18px;
        font-weight: 750;
        margin-bottom: 9px;
    }
    .sidebar-description {
        color: var(--muted) !important;
        font-size: 13px;
        line-height: 1.7;
    }
    .sidebar-section {
        font-size: 16px;
        font-weight: 750;
        margin: 8px 0 12px;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-baseweb="select"] input {
        background: #352244 !important;
        color: #F5EAFE !important;
        -webkit-text-fill-color: #F5EAFE !important;
        border: 1px solid #a65ae1 !important;
        border-radius: 10px !important;
    }
    [data-testid="stSidebar"] .stButton button {
        background: #382347;
        color: white;
        border: 1px solid #a65ae1;
        border-radius: 10px;
        min-height: 44px;
        font-weight: 650;
    }
    [data-testid="stSidebar"] .stButton button:hover {
        background: #66318a;
        border-color: #d88aff;
    }

    /* Portal-rendered selectbox dropdown menu (outside stSidebar in DOM) */
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    div[data-baseweb="menu"] {
        background: #241333 !important;
        background-color: #241333 !important;
        border: 1px solid #8B45B5 !important;
        border-radius: 12px !important;
        box-shadow: 0 14px 36px rgba(10, 4, 20, 0.72) !important;
    }

    ul[role="listbox"],
    div[role="listbox"] {
        background: #241333 !important;
        background-color: #241333 !important;
        color: #F5EAFE !important;
    }

    li[role="option"],
    div[role="option"] {
        background: #241333 !important;
        background-color: #241333 !important;
        color: #F5EAFE !important;
        padding: 11px 14px !important;
    }

    li[role="option"] *,
    div[role="option"] * {
        color: inherit !important;
        background: transparent !important;
    }

    li[role="option"]:hover,
    div[role="option"]:hover,
    li[role="option"][data-highlighted="true"],
    div[role="option"][data-highlighted="true"] {
        background: #633080 !important;
        background-color: #633080 !important;
        color: #FFFFFF !important;
    }

    li[role="option"][aria-selected="true"],
    div[role="option"][aria-selected="true"] {
        background: #713B91 !important;
        background-color: #713B91 !important;
        color: #FFFFFF !important;
    }

    ul[role="listbox"]::-webkit-scrollbar,
    div[role="listbox"]::-webkit-scrollbar {
        width: 6px;
    }

    ul[role="listbox"]::-webkit-scrollbar-thumb,
    div[role="listbox"]::-webkit-scrollbar-thumb {
        background: #A855F7;
        border-radius: 10px;
    }

    /* Section styling */
    .section-title {
        font-size: 25px;
        font-weight: 800;
        color: white;
        margin: 27px 0 7px;
    }
    .section-subtitle {
        color: var(--muted);
        font-size: 14px;
        margin: 0 0 18px;
    }

    .stats-row {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 12px;
        margin: 18px 0 30px;
    }
    .stat-card {
        display: flex;
        align-items: center;
        gap: 13px;
        padding: 15px;
        min-height: 76px;
        border-radius: 13px;
        background: rgba(54,34,76,.65);
        border: 1px solid var(--border);
        backdrop-filter: blur(10px);
    }
    .stat-icon { font-size: 27px; color: #e18bff; }
    .stat-value { font-size: 20px; font-weight: 800; color: white; }
    .stat-label { font-size: 12px; color: #d5c4e4; line-height: 1.4; }

    .stButton button {
        border-radius: 12px;
        font-weight: 600;
    }
    div[data-testid="stHorizontalBlock"] .stButton button {
        width: 100%;
        min-height: 62px;
        text-align: left;
        padding: 12px 16px;
        background: linear-gradient(135deg, #2a1b3a, #21162f);
        color: #f8f4ff;
        border: 1px solid rgba(207,151,255,.28);
    }
    div[data-testid="stHorizontalBlock"] .stButton button:hover {
        border-color: #d88aff;
        background: #39224d;
    }

    .stTextInput input {
        background: #281a38 !important;
        color: white !important;
        border: 1px solid #a95ae0 !important;
        border-radius: 12px !important;
        min-height: 52px;
        font-size: 15px;
    }
    .stTextInput input::placeholder { color: #c5b4d2 !important; }
    .stButton button[kind="primary"],
    .stFormSubmitButton button {
        background: linear-gradient(135deg, #c15cf4, #8739ce);
        color: white;
        border: none;
        border-radius: 11px;
        min-height: 48px;
        font-weight: 750;
    }

    .stChatMessage {
        background: rgba(43,27,61,.72);
        border: 1px solid var(--border);
        border-radius: 13px;
    }

    [data-testid="stExpander"] {
        border: 1px solid var(--border);
        border-radius: 12px;
        background: rgba(33,20,47,.82);
    }

    @media (max-width: 900px) {
        .stats-row { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 520px) {
        .stats-row { grid-template-columns: 1fr 1fr; gap: 8px; }
        .stat-card { padding: 10px; gap: 7px; }
        .stat-value { font-size: 16px; }
        .stat-label { font-size: 10px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# SETTINGS & RAG INITIALIZATION
# ---------------------------------------------------------
def get_setting(name, default=None):
    try:
        return st.secrets[name]
    except Exception:
        return os.environ.get(name, default)


@st.cache_resource(show_spinner="Loading Odoo documentation knowledge base...")
def load_rag(api_key):
    use_reranker = str(get_setting("USE_RERANKER", "1")) != "0"
    kb = KnowledgeBase(str(BASE_DIR / "data"), use_reranker=use_reranker)
    llm = make_llm(api_key)
    rewriter = make_rewriter(api_key)
    return kb, llm, rewriter


api_key = get_setting("GROQ_API_KEY")
if not api_key:
    st.error("GROQ_API_KEY is missing. Add it in Streamlit secrets or as an environment variable.")
    st.stop()

kb, llm, rewriter = load_rag(api_key)
group_labels = {label: gid for gid, label in kb.groups}
app_options = ["All apps"] + list(group_labels.keys())


# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_question" not in st.session_state:
    st.session_state.pending_question = ""


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-logo">odoo<span>.</span></div>
            <div class="sidebar-heading">📘 Docs Assistant</div>
            <div class="sidebar-description">
                Your AI assistant for the official <b>Odoo 20.0</b>
                user documentation.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()
    st.markdown('<div class="sidebar-section">▦ Odoo Applications</div>', unsafe_allow_html=True)

    selected_app = st.selectbox(
        "Select an application",
        app_options,
        index=0,
        key="selected_app",
    )
    group = None if selected_app == "All apps" else group_labels[selected_app]
    st.caption("Choose an app to focus the documentation search. Use All apps for general questions.")

    st.divider()
    st.markdown('<div class="sidebar-section">ⓘ About</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="sidebar-description">
            Answers questions using official Odoo 20.0 documentation
            and provides references to source pages.<br><br>
            Independent project. Not affiliated with or endorsed by Odoo S.A.<br><br>
            Content: Odoo Documentation (CC BY-SA 4.0).
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()
    if st.button("🗑️  Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_question = ""
        st.rerun()

    st.markdown(
        """
        <div style="margin-top:22px;color:#bdaacd;font-size:11px;text-align:center;">
            ODOO 20.0 DOCUMENTATION ASSISTANT
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==================================================
# VIDEO HERO SECTION
# ==================================================

video_path = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "videos",
    "odoo_hero.mp4"
)

if os.path.exists(video_path):
    with open(video_path, "rb") as video_file:
        video_base64 = base64.b64encode(video_file.read()).decode("utf-8")

    components.html(
        f"""
        <div class="video-hero">
            <video
                autoplay
                muted
                loop
                playsinline
                preload="auto"
                class="hero-video"
            >
                <source
                    src="data:video/mp4;base64,{video_base64}"
                    type="video/mp4"
                >
            </video>
        </div>

        <style>
            html, body {{
                margin: 0;
                padding: 0;
                background: transparent;
                overflow: hidden;
            }}

            .video-hero {{
                width: 100%;
                height: 340px;
                position: relative;
                overflow: hidden;
                border-radius: 20px;
                border: 1px solid rgba(192, 110, 255, 0.4);
                background: #160a24;
            }}

            .hero-video {{
                display: block;
                width: 100%;
                height: 100%;
                object-fit: cover;
                object-position: center;
                border: none;
            }}
        </style>
        """,
        height=350,
        scrolling=False,
    )
else:
    st.error("Hero video not found. Check videos/odoo_hero.mp4")


# ---------------------------------------------------------
# STATISTICS
# ---------------------------------------------------------
n_pages = len({m["source_path"] for m in kb.meta})

st.markdown(
    f"""
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-icon">▤</div>
        <div><div class="stat-value">{n_pages:,}</div><div class="stat-label">Documentation Pages</div></div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">▱</div>
        <div><div class="stat-value">{len(kb.groups)}</div><div class="stat-label">Apps and Sections</div></div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">♢</div>
        <div><div class="stat-value">Cited</div><div class="stat-label">Answers with Sources</div></div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">ϟ</div>
        <div><div class="stat-value">AI-Powered</div><div class="stat-label">Retrieval Augmented Generation</div></div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# SUGGESTED QUESTIONS
# ---------------------------------------------------------
st.markdown('<div class="section-title">✦ Explore Odoo Documentation</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-subtitle">Start with a common question or enter your own.</div>',
    unsafe_allow_html=True,
)

col1, col2 = st.columns(2)
for index, (emoji, question) in enumerate(SUGGESTIONS):
    target_col = col1 if index % 2 == 0 else col2
    with target_col:
        if st.button(
            f"{emoji}   {question}   →",
            key=f"suggestion_{index}",
            use_container_width=True,
        ):
            st.session_state.pending_question = question


# ---------------------------------------------------------
# QUESTION INPUT
# ---------------------------------------------------------
with st.form("question_form", clear_on_submit=True):
    input_col, button_col = st.columns([8, 1])
    with input_col:
        question_input = st.text_input(
            "Ask your question",
            placeholder="Ask your question about Odoo 20.0...",
            label_visibility="collapsed",
        )
    with button_col:
        submitted = st.form_submit_button("➤ Ask", type="primary", use_container_width=True)

if submitted and question_input.strip():
    st.session_state.pending_question = question_input.strip()


# ---------------------------------------------------------
# SOURCE RENDERER
# ---------------------------------------------------------
def show_sources(sources):
    if not sources:
        return
    with st.expander(f"📎 Sources ({len(sources)})"):
        for s in sources:
            label = (
                f"**[{s['n']}]** "
                + (f"[{s['section']}]({s['url']})" if s.get("url") else f"{s['section']}")
            )
            st.markdown(label)
            if s.get("current_content") == "changed" and s.get("url"):
                st.caption("This page has changed in the current Odoo docs: the link opens the newer version.")
            elif s.get("current_content") == "changed":
                st.caption("This page has changed in the current Odoo docs.")
            elif s.get("current_content") == "no_match":
                st.caption("No matching page was found in the current Odoo docs.")


# ---------------------------------------------------------
# ANSWER QUESTION
# ---------------------------------------------------------
if st.session_state.pending_question:
    question = st.session_state.pending_question
    st.session_state.pending_question = ""

    st.session_state.messages.append({"role": "user", "content": question})

    try:
        with st.spinner("Searching Odoo documentation and preparing your answer..."):
            res = answer_question(
                kb,
                llm,
                question,
                k=6,
                group=group,
                rewriter=rewriter,
            )

        if res["answer"] is None:
            answer = "The language model is busy or rate-limited right now. Please try again in a minute."
            sources = []
            is_error = True
        else:
            answer = res["answer"]
            sources = res["sources"]
            is_error = False

        st.session_state.messages.append(
            {"role": "assistant", "content": answer, "sources": sources, "is_error": is_error}
        )

    except Exception as error:
        st.session_state.messages.append(
            {"role": "assistant", "content": f"Unable to generate an answer: {error}", "sources": [], "is_error": True}
        )


# ---------------------------------------------------------
# CHAT HISTORY
# ---------------------------------------------------------
if st.session_state.messages:
    st.markdown('<div class="section-title">Conversation</div>', unsafe_allow_html=True)
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["role"] == "assistant" and message.get("is_error"):
                st.warning(message["content"])
            else:
                st.markdown(message["content"])
                if message["role"] == "assistant":
                    show_sources(message.get("sources", []))


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown(
    """
    <div style="
        margin-top:55px;
        padding:20px 0;
        border-top:1px solid rgba(210,145,255,.18);
        text-align:center;
        color:#bdaacd;
        font-size:12px;">
        Odoo 20.0 Documentation Assistant<br>
        Built with Retrieval Augmented Generation
    </div>
    """,
    unsafe_allow_html=True,
)
