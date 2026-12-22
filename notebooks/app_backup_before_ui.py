"""Streamlit app: Odoo 20.0 documentation assistant."""

import os
import streamlit as st

from rag_core import (
    KnowledgeBase,
    make_llm,
    make_rewriter,
    answer_question,
    REFUSAL,
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Odoo 20.0 Docs Assistant",
    page_icon="📘",
    layout="centered",
)

# --------------------------------------------------
# CUSTOM UI STYLING
# --------------------------------------------------

CSS = """
<style>
#MainMenu,
footer,
[data-testid="stToolbar"],
[data-testid="stDecoration"] {
    visibility: hidden;
    height: 0;
}

.block-container {
    padding-top: 2rem;
    max-width: 860px;
}

.hero {
    background: linear-gradient(
        135deg,
        #0F766E 0%,
        #115E59 55%,
        #134E4A 100%
    );
    color: #fff;
    border-radius: 18px;
    padding: 28px 32px;
    margin-bottom: 22px;
    box-shadow: 0 8px 24px rgba(15,118,110,.18);
}

.hero h1 {
    color: #fff;
    font-size: 2rem;
    font-weight: 700;
    letter-spacing: -.02em;
    margin: 0 0 6px 0;
    padding: 0;
}

.hero p {
    color: rgba(255,255,255,.88);
    margin: 0 0 14px 0;
    font-size: 1.02rem;
}

.pill {
    display: inline-block;
    background: rgba(255,255,255,.16);
    border: 1px solid rgba(255,255,255,.28);
    color: #fff;
    border-radius: 999px;
    padding: 3px 12px;
    margin: 0 8px 6px 0;
    font-size: .8rem;
}

.tag {
    display: inline-block;
    background: #FEF3C7;
    color: #92400E;
    border-radius: 6px;
    padding: 1px 8px;
    font-size: .7rem;
    font-weight: 600;
    vertical-align: middle;
    margin-left: 8px;
    letter-spacing: .04em;
}

.section-label {
    color: #6B7280;
    font-size: .78rem;
    font-weight: 600;
    letter-spacing: .08em;
    text-transform: uppercase;
    margin: 6px 0 8px;
}

div[data-testid="stButton"] > button {
    border-radius: 12px;
    border: 1px solid #E5E7EB;
    background: #fff;
    color: #1F2937;
    text-align: left;
    padding: 14px 16px;
    min-height: 64px;
    width: 100%;
    transition: all .15s ease;
}

div[data-testid="stButton"] > button:hover {
    border-color: #0F766E;
    color: #0F766E;
    box-shadow: 0 4px 14px rgba(15,118,110,.12);
    transform: translateY(-1px);
}

[data-testid="stChatMessage"] {
    background: #fff;
    border: 1px solid #E5E7EB;
    border-radius: 14px;
    padding: 14px 16px;
    margin-bottom: 12px;
}

[data-testid="stChatInput"] {
    border-radius: 14px;
}

[data-testid="stExpander"] {
    border: 1px solid #E5E7EB;
    border-radius: 10px;
    background: #F9FAFB;
}

[data-testid="stSidebar"] {
    background: #fff;
    border-right: 1px solid #E5E7EB;
}

.note {
    color: #6B7280;
    font-size: .78rem;
    line-height: 1.5;
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


# --------------------------------------------------
# CONFIGURATION AND API KEY
# --------------------------------------------------

def get_setting(name, default=None):
    """Read Streamlit secrets, then environment variables."""
    try:
        return st.secrets[name]
    except Exception:
        return os.environ.get(name, default)


def get_api_key():
    return get_setting("GROQ_API_KEY")


@st.cache_resource(
    show_spinner="Loading the Odoo knowledge base (first run takes a minute)..."
)
def load_kb():
    use_reranker = str(get_setting("USE_RERANKER", "1")) != "0"
    return KnowledgeBase("data", use_reranker=use_reranker)


api_key = get_api_key()

if not api_key:
    st.error(
        "GROQ_API_KEY is missing. "
        "Add it in the app's Secrets or as an environment variable."
    )
    st.stop()

kb = load_kb()
llm = make_llm(api_key)
rewriter = make_rewriter(api_key)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("### 📘 Docs Assistant")

    st.write(
        "Answers questions from the **official Odoo 20.0 user "
        "documentation** and shows which pages it used. "
        "It will say so if the documentation does not contain the answer."
    )

    labels = {label: gid for gid, label in kb.groups}

    choice = st.selectbox(
        "Limit to one app (optional)",
        ["All apps"] + list(labels),
    )

    group = None if choice == "All apps" else labels[choice]

    st.caption(
        "Leave this on All apps unless you are sure which app your question belongs to."
    )

    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.markdown(
        '<div class="note">'
        'Independent project. Not affiliated with, endorsed by or sponsored by Odoo S.A.'
        '<br>Content: '
        '<a href="https://github.com/odoo/documentation" target="_blank">'
        'odoo/documentation</a> (CC BY-SA 4.0).'
        '</div>',
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

n_pages = len({m["source_path"] for m in kb.meta})

st.markdown(
    f'<div class="hero">'
    f'<h1>Odoo Docs Assistant '
    f'<span class="tag">UNOFFICIAL</span></h1>'
    f'<p>Ask how to do something in Odoo and get step-by-step '
    f'answers with citations to the documentation.</p>'
    f'<span class="pill">Odoo 20.0</span>'
    f'<span class="pill">{n_pages:,} documentation pages</span>'
    f'<span class="pill">{len(kb.groups)} apps and sections</span>'
    f'<span class="pill">Cited answers</span>'
    f'</div>',
    unsafe_allow_html=True,
)


# --------------------------------------------------
# CHAT SESSION
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# --------------------------------------------------
# SUGGESTED QUESTIONS
# --------------------------------------------------

EXAMPLES = [
    "How do I create a reordering rule?",
    "How do I set up delivery in two steps (pick and ship)?",
    "How do I add a discount on a quotation?",
    "How do I request time off?",
]

clicked = None

if not st.session_state.messages:

    st.markdown(
        '<div class="section-label">Try a question</div>',
        unsafe_allow_html=True,
    )

    cols = st.columns(2)

    for n, example in enumerate(EXAMPLES):

        if cols[n % 2].button(
            example,
            key=example,
            use_container_width=True,
        ):
            clicked = example


# --------------------------------------------------
# SOURCE REFERENCES
# --------------------------------------------------

def show_sources(sources):

    if sources:

        with st.expander(f"📎 Sources ({len(sources)})"):

            for source in sources:

                label = (
                    f"**[{source['n']}]** "
                    + (
                        f"[{source['section']}]({source['url']})"
                        if source.get("url")
                        else source["section"]
                    )
                )

                st.markdown(label)

                if (
                    source.get("current_content") == "changed"
                    and source.get("url")
                ):
                    st.caption(
                        "This page has changed in the current Odoo docs. "
                        "The link opens the newer version."
                    )

                elif source.get("current_content") == "changed":
                    st.caption(
                        "This page has changed in the current Odoo docs."
                    )

                elif source.get("current_content") == "no_match":
                    st.caption(
                        "No matching page was found in the current Odoo docs."
                    )


# --------------------------------------------------
# DISPLAY PREVIOUS CHAT MESSAGES
# --------------------------------------------------

for message in st.session_state.messages:

    avatar = "🧑‍💼" if message["role"] == "user" else "📘"

    with st.chat_message(message["role"], avatar=avatar):

        st.markdown(message["content"])

        if message["role"] == "assistant":
            show_sources(message.get("sources"))


# --------------------------------------------------
# USER INPUT AND RAG RESPONSE
# --------------------------------------------------

question = (
    st.chat_input(
        "Ask a question about Odoo, e.g. how do I create a quotation?"
    )
    or clicked
)

if question:

    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    with st.chat_message("user", avatar="🧑‍💼"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="📘"):

        with st.spinner("Searching the documentation..."):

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
                "The language model is busy or rate-limited right now. "
                "Please try again in a minute."
            )

            st.warning(text)
            sources = []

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