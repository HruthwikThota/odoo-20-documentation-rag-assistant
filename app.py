"""Odoo 20.0 Documentation RAG Assistant."""

import base64
import os
import streamlit as st

from rag_core import (
    KnowledgeBase,
    make_llm,
    make_rewriter,
    answer_question,
)

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Odoo Docs Assistant",
    page_icon="📘",
    layout="wide",
)

# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>
#MainMenu, footer, [data-testid="stToolbar"],
[data-testid="stDecoration"] {
    visibility: hidden;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

/* Keep main canvas contrast consistent across light/dark host themes */
[data-testid="stAppViewContainer"],
[data-testid="stAppViewContainer"] > .main {
    color: #1F2937;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #F8F4F8;
    border-right: 1px solid #E6D9E7;
    color: #2D1F2D;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] div,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #2D1F2D;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] .stCaption {
    color: #5A4B5C !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-baseweb="select"] span,
[data-testid="stSidebar"] [data-baseweb="select"] svg {
    background-color: #FFFFFF !important;
    color: #2D1F2D !important;
    fill: #2D1F2D !important;
    border-color: #D6C3D8 !important;
}

ul[data-testid="stSelectboxVirtualDropdown"],
div[data-baseweb="popover"] li,
div[data-baseweb="popover"] div {
    color: #2D1F2D !important;
}

.hero {
    background: linear-gradient(120deg, #F3EAF4, #FBF8FC);
    border: 1px solid #E8DCEC;
    border-radius: 22px;
    padding: 24px;
    margin: 15px 0 22px;
    color: #2D1F2D;
}

.hero-title {
    color: #714B67 !important;
    font-size: 2.2rem;
    font-weight: 750;
    margin: 0;
}

.hero-subtitle {
    color: #3F3140 !important;
    font-size: 1.05rem;
    margin-top: 8px;
}

.unofficial {
    display: inline-block;
    background: #F8E2E9;
    color: #5E3653 !important;
    border: 1px solid #E4C2D0;
    border-radius: 20px;
    padding: 5px 12px;
    font-size: 12px;
    font-weight: 700;
    vertical-align: middle;
}

.stat {
    background: #FFFFFF;
    border: 1px solid #E9DDEB;
    border-radius: 13px;
    padding: 13px;
    text-align: center;
    color: #5E3653 !important;
    font-weight: 600;
    margin-bottom: 10px;
}

.section-heading {
    color: #5E3653 !important;
    font-size: 1.35rem;
    font-weight: 700;
    margin: 22px 0 12px;
}

div[data-testid="stButton"] > button {
    border: 1px solid #D8C4DA;
    border-radius: 13px;
    background: #FFFFFF;
    color: #2D1F2D !important;
    min-height: 65px;
    text-align: left;
    padding: 12px 16px;
    transition: 0.2s ease;
}

div[data-testid="stButton"] > button p,
div[data-testid="stButton"] > button span {
    color: #2D1F2D !important;
}

div[data-testid="stButton"] > button:hover {
    border-color: #714B67;
    background: #FDF9FE;
    color: #5E3653 !important;
    box-shadow: 0 4px 14px rgba(113,75,103,0.14);
}

[data-testid="stChatMessage"] {
    border: 1px solid #DFD2E1;
    border-radius: 15px;
    padding: 15px;
    margin-bottom: 12px;
    background: #FFFFFF;
    color: #1F2937;
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] code,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
    color: #1F2937 !important;
}

[data-testid="stChatMessage"] a {
    color: #6B3FA0 !important;
    text-decoration: underline;
}

[data-testid="stChatInput"] {
    border-color: #9D739B;
    border-radius: 15px;
    background: #FFFFFF !important;
}

[data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] input {
    color: #1F2937 !important;
    -webkit-text-fill-color: #1F2937 !important;
    background: #FFFFFF !important;
}

[data-testid="stChatInput"] textarea::placeholder,
[data-testid="stChatInput"] input::placeholder {
    color: #6B7280 !important;
    -webkit-text-fill-color: #6B7280 !important;
    opacity: 1 !important;
}

[data-testid="stExpander"] {
    border: 1px solid #D8C4DA;
    border-radius: 12px;
    background: #FBF9FC;
    color: #2D1F2D;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] p,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"],
[data-testid="stExpander"] [data-testid="stCaptionContainer"] {
    color: #2D1F2D !important;
}

[data-testid="stExpander"] a {
    color: #6B3FA0 !important;
}

.sidebar-note {
    color: #4A3C4C !important;
    font-size: 0.82rem;
    line-height: 1.6;
}

.sidebar-note a {
    color: #6B3FA0 !important;
    text-decoration: underline;
}

@media (max-width: 768px) {
    .block-container {
        padding-top: 1rem;
        padding-left: 0.9rem;
        padding-right: 0.9rem;
    }

    .hero {
        padding: 18px;
        border-radius: 16px;
    }

    .hero-title {
        font-size: 1.65rem;
    }

    .hero-subtitle {
        font-size: 0.96rem;
    }

    div[data-testid="stButton"] > button {
        min-height: 52px;
        padding: 10px 12px;
    }
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# SETTINGS AND API KEY
# ==================================================

def get_setting(name, default=None):
    try:
        return st.secrets[name]
    except Exception:
        return os.environ.get(name, default)


def get_api_key():
    return get_setting("GROQ_API_KEY")


@st.cache_resource(
    show_spinner="Loading Odoo documentation knowledge base..."
)
def load_kb():
    use_reranker = str(get_setting("USE_RERANKER", "1")) != "0"
    return KnowledgeBase("data", use_reranker=use_reranker)


api_key = get_api_key()

if not api_key:
    st.error("GROQ_API_KEY is missing. Check your Streamlit secrets.")
    st.stop()

kb = load_kb()
llm = make_llm(api_key)
rewriter = make_rewriter(api_key)


# ==================================================
# IMAGE PATHS
# ==================================================

LOGO = "assets/odoo-logo.webp"
APPS_IMAGE = "assets/odoo-apps.webp"
DEVELOPER_IMAGE = "assets/odoo-developer.webp"


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    if os.path.exists(LOGO):
        st.image(LOGO, width=190)

    st.markdown("### 📘 Docs Assistant")

    st.write(
        "Your AI assistant for the official "
        "**Odoo 20.0 user documentation**."
    )

    st.divider()

    st.markdown("### Odoo Applications")

    labels = {label: gid for gid, label in kb.groups}

    choice = st.selectbox(
        "Select an application",
        ["All apps"] + list(labels),
    )

    group = None if choice == "All apps" else labels[choice]

    st.caption(
        "Choose an app to restrict documentation search. "
        "Use All apps for general questions."
    )

    st.divider()

    if st.button("🗑️ Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.markdown("### About")

    st.markdown(
        """
        <div class="sidebar-note">
        Answers questions using official Odoo 20.0 documentation
        and provides references to the source pages.
        <br><br>
        Independent project. Not affiliated with or endorsed by Odoo S.A.
        <br><br>
        Content:
        <a href="https://github.com/odoo/documentation" target="_blank">
        Odoo Documentation</a> (CC BY-SA 4.0).
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==================================================
# PREMIUM VIDEO HERO SECTION
# ==================================================

VIDEO_PATH = "videos/odoo_hero.mp4"

st.markdown("""
<style>
.hero-video-container {
    position: relative;
    width: 100%;
    overflow: hidden;
    border-radius: 18px;
    margin: 8px 0 24px 0;
    background: #100820;
    border: 1px solid rgba(190, 90, 255, 0.35);
}

.hero-video-container video {
    display: block;
    width: 100%;
    height: auto;
    object-fit: cover;
    border-radius: 18px;
}
</style>
""", unsafe_allow_html=True)

if os.path.exists(VIDEO_PATH):
    with open(VIDEO_PATH, "rb") as video_file:
        video_bytes = video_file.read()

    video_base64 = base64.b64encode(video_bytes).decode("utf-8")

    st.markdown(f"""
    <div class="hero-video-container">
        <video autoplay muted loop playsinline preload="auto">
            <source src="data:video/mp4;base64,{video_base64}"
                    type="video/mp4">
        </video>
    </div>
    """, unsafe_allow_html=True)
else:
    st.error("Hero video not found. Check videos/odoo_hero.mp4")


# ==================================================
# PROJECT STATISTICS
# ==================================================

n_pages = len({m["source_path"] for m in kb.meta})

s1, s2, s3, s4 = st.columns(4)

with s1:
    st.markdown(
        '<div class="stat">📘<br>Odoo 20.0</div>',
        unsafe_allow_html=True,
    )

with s2:
    st.markdown(
        f'<div class="stat">📄<br>{n_pages:,} documentation pages</div>',
        unsafe_allow_html=True,
    )

with s3:
    st.markdown(
        f'<div class="stat">📚<br>{len(kb.groups)} apps and sections</div>',
        unsafe_allow_html=True,
    )

with s4:
    st.markdown(
        '<div class="stat">🔗<br>Cited answers</div>',
        unsafe_allow_html=True,
    )


# ==================================================
# CHAT SESSION
# ==================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==================================================
# SUGGESTED QUESTIONS
# ==================================================

st.markdown(
    '<div class="section-heading">⚡ Try a question</div>',
    unsafe_allow_html=True,
)

EXAMPLES = [
    "How do I add a discount on a quotation?",
    "How do I create a reordering rule?",
    "How do I set up delivery in two steps (pick and ship)?",
    "How do I request time off?",
]

clicked = None

if not st.session_state.messages:

    col1, col2 = st.columns(2)

    for i, example in enumerate(EXAMPLES):

        target = col1 if i % 2 == 0 else col2

        with target:
            if st.button(
                example,
                key=f"example_{i}",
                use_container_width=True,
            ):
                clicked = example


# ==================================================
# SOURCE REFERENCES
# ==================================================

def show_sources(sources):

    if not sources:
        return

    with st.expander(f"📎 Documentation Sources ({len(sources)})"):

        for source in sources:

            if source.get("url"):
                label = (
                    f"**[{source['n']}]** "
                    f"[{source['section']}]({source['url']})"
                )
            else:
                label = (
                    f"**[{source['n']}]** {source['section']}"
                )

            st.markdown(label)

            if source.get("current_content") == "changed":
                st.caption(
                    "This page has changed in the current Odoo documentation."
                )

            elif source.get("current_content") == "no_match":
                st.caption(
                    "No matching page was found in the current Odoo documentation."
                )


# ==================================================
# DISPLAY CHAT HISTORY
# ==================================================

for message in st.session_state.messages:

    avatar = "🧑‍💼" if message["role"] == "user" else "📘"

    with st.chat_message(message["role"], avatar=avatar):

        st.markdown(message["content"])

        if message["role"] == "assistant":
            show_sources(message.get("sources", []))


# ==================================================
# USER QUESTION AND RAG RESPONSE
# ==================================================

question = (
    st.chat_input(
        "Ask your question about Odoo 20.0..."
    )
    or clicked
)

if question:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user", avatar="🧑‍💼"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="📘"):

        with st.spinner("Searching Odoo documentation..."):

            res = answer_question(
                kb,
                llm,
                question,
                k=6,
                group=group,
                rewriter=rewriter,
            )

        if res["answer"] is None:

            text = (
                "The language model is busy or rate-limited. "
                "Please try again in a minute."
            )

            sources = []
            st.warning(text)

        else:

            text = res["answer"]
            sources = res["sources"]

            st.markdown(text)
            show_sources(sources)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": text,
            "sources": sources,
        }
    )
