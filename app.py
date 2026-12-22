"""Odoo 20.0 Documentation RAG Assistant (Streamlit UI)."""

import base64
import os
from pathlib import Path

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
# ICONS (Lucide-style line icons, rendered with CSS masks)
# ==================================================
# Icons are drawn from CSS data-URIs instead of inline <svg> markup, because
# Streamlit's markdown renderer is not guaranteed to keep inline SVG elements.

ICON_PATHS = {
    "book-open": '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>'
                 '<path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/>'
              '<path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/>'
              '<path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    "shield-check": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>'
                    '<path d="m9 12 2 2 4-4"/>',
    "zap": '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/>',
    "message-square": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "box": '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/>'
           '<path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "trash": '<path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/>'
             '<path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/>'
             '<line x1="10" x2="10" y1="11" y2="17"/><line x1="14" x2="14" y1="11" y2="17"/>',
    "sparkles": '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>'
                '<path d="M20 3v4"/><path d="M22 5h-4"/><path d="M4 17v2"/><path d="M5 18H3"/>',
    "send": '<path d="M14.536 21.686a.5.5 0 0 0 .937-.024l6.5-19a.496.496 0 0 0-.635-.635l-19 6.5a.5.5 0 0 0-.024.937l7.93 3.18a2 2 0 0 1 1.112 1.11z"/>'
            '<path d="m21.854 2.147-10.94 10.939"/>',
    "tag": '<path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/>'
           '<circle cx="7.5" cy="7.5" r=".5"/>',
    "truck": '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/>'
             '<path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14"/>'
             '<circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/>',
    "calendar": '<path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/>'
                '<path d="M8 14h.01"/><path d="M12 14h.01"/><path d="M16 14h.01"/>'
                '<path d="M8 18h.01"/><path d="M12 18h.01"/><path d="M16 18h.01"/>',
    "chevron-right": '<path d="m9 18 6-6-6-6"/>',
    "grid": '<rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/>'
            '<rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/>',
}


def icon_uri(name, color="#000000", stroke=1.8):
    """Return a base64 SVG data-URI for a named icon."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" '
        f'stroke-linejoin="round">{ICON_PATHS[name]}</svg>'
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def build_icon_css():
    rules = []

    # generic mask icons: <span class="ico ico-NAME"></span>
    for name in ICON_PATHS:
        uri = icon_uri(name)
        rules.append(
            f'.ico-{name}{{-webkit-mask-image:url("{uri}");mask-image:url("{uri}");}}'
        )

    # suggestion buttons: icon on the left, chevron on the right
    suggestion_icons = ["tag", "box", "truck", "calendar"]
    for i, name in enumerate(suggestion_icons):
        uri = icon_uri(name)
        rules.append(
            f'.st-key-example_{i} button::before{{'
            f'-webkit-mask-image:url("{uri}");mask-image:url("{uri}");}}'
        )
    chevron = icon_uri("chevron-right")
    rules.append(
        '[class*="st-key-example_"] button::after{'
        f'-webkit-mask-image:url("{chevron}");mask-image:url("{chevron}");}}'
    )

    # clear-chat button icon
    trash = icon_uri("trash")
    rules.append(
        '.st-key-clear_chat button::before{'
        f'-webkit-mask-image:url("{trash}");mask-image:url("{trash}");}}'
    )

    # send button icon (white)
    send = icon_uri("send")
    rules.append(
        '[data-testid="stChatInputSubmitButton"]::after{'
        f'-webkit-mask-image:url("{send}");mask-image:url("{send}");}}'
    )

    # coloured icons used as plain background images
    sparkles = icon_uri("sparkles", "#d9a7ff", 1.7)
    rules.append(
        '[data-testid="stChatInput"] textarea{'
        f'background-image:url("{sparkles}");}}'
    )
    grid = icon_uri("grid", "#e9d5ff", 1.7)
    rules.append(
        '[data-testid="stSidebar"] [data-baseweb="select"] > div{'
        f'background-image:url("{grid}");}}'
    )
    return "\n".join(rules)


# ==================================================
# CUSTOM CSS
# ==================================================

CSS = """
@import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap");

:root {
    --rag-text: #f3eefb;
    --rag-muted: #c9bbe0;
    --rag-soft: #a898c4;
    --rag-accent: #b866ff;
    --rag-accent-2: #7c4dff;
    --rag-border: rgba(196, 148, 255, 0.28);
    --rag-glass: rgba(255, 255, 255, 0.05);
}

/* ---------- base ---------- */
html, body, .stApp, .stApp p, .stApp label, .stApp li, .stApp textarea,
.stApp input, .stApp h1, .stApp h2, .stApp h3 {
    font-family: "Inter", "Segoe UI", system-ui, -apple-system, Roboto,
                 "Helvetica Neue", Arial, sans-serif;
}

#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {
    visibility: hidden;
}

.stApp {
    color: var(--rag-text);
    background:
        radial-gradient(1100px 620px at 88% -8%, rgba(168, 85, 247, 0.30), transparent 62%),
        radial-gradient(900px 520px at 6% 108%, rgba(124, 58, 237, 0.20), transparent 60%),
        linear-gradient(180deg, #160b28 0%, #0e0717 100%);
}

[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent; }

[data-testid="stHeader"] { background: transparent; }
[data-testid="stHeader"] button, [data-testid="stHeader"] svg,
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stExpandSidebarButton"] { color: #e9d5ff !important; }

.block-container {
    max-width: 1450px;
    padding-top: 1.4rem;
    padding-bottom: 7rem;
}

.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li { color: var(--rag-text); }

.stApp [data-testid="stMarkdownContainer"] a { color: #d8a7ff; text-decoration: underline; }
.stApp [data-testid="stMarkdownContainer"] code {
    background: rgba(255, 255, 255, 0.10); color: #f5d0fe; border-radius: 6px; padding: 0.1em 0.4em;
}
.stApp [data-testid="stCaptionContainer"], .stApp .stCaption { color: var(--rag-soft) !important; }
[data-testid="stSpinner"], [data-testid="stSpinner"] * { color: var(--rag-muted) !important; }

[data-testid="stAlert"] {
    background: rgba(250, 204, 21, 0.10); border: 1px solid rgba(250, 204, 21, 0.35); border-radius: 14px;
}
[data-testid="stAlert"] p, [data-testid="stAlert"] div { color: #fde68a !important; }

/* ---------- generic mask icons ---------- */
.ico {
    display: inline-block; flex: 0 0 auto; width: 1.25rem; height: 1.25rem;
    background: currentColor;
    -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat;
    -webkit-mask-position: center; mask-position: center;
    -webkit-mask-size: contain; mask-size: contain;
}
.ico-grad { background: linear-gradient(135deg, #f5d0fe 0%, #c084fc 55%, #f472b6 100%); }

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #4b2260 0%, #33184a 52%, #271237 100%);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}
[data-testid="stSidebar"] > div:first-child,
[data-testid="stSidebarContent"] { background: transparent; }
[data-testid="stSidebarContent"] { padding: 0.4rem 0.6rem 1.2rem; }

[data-testid="stSidebar"] p, [data-testid="stSidebar"] label,
[data-testid="stSidebar"] span, [data-testid="stSidebar"] li,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { color: #efe6fa; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] .stCaption { color: #d6c6ec !important; font-size: 0.86rem; line-height: 1.55; }
[data-testid="stSidebar"] hr { border-color: rgba(255, 255, 255, 0.14); margin: 1.1rem 0; }

[data-testid="stSidebar"] [data-testid="stImage"] img {
    filter: brightness(0) invert(1);      /* show the Odoo logo in white */
}

.rag-brand-fallback {
    color: #ffffff; font-size: 2.6rem; font-weight: 800; letter-spacing: -0.03em; padding: 0.4rem 0.2rem;
}

.rag-nav-pill {
    display: flex; align-items: center; gap: 0.6rem; margin: 0.9rem 0 0.8rem;
    padding: 0.78rem 1rem; border-radius: 12px; color: #fff; font-weight: 600; font-size: 1.02rem;
    background: linear-gradient(135deg, #a64bd1 0%, #7b3fb8 100%);
    box-shadow: 0 8px 22px rgba(110, 40, 170, 0.35), inset 0 0 0 1px rgba(255, 255, 255, 0.14);
}
.rag-side-text { color: #e4d6f4; font-size: 0.95rem; line-height: 1.6; margin: 0.4rem 0 0.2rem; }
.rag-side-heading {
    display: flex; align-items: center; gap: 0.55rem; color: #ffffff; font-weight: 700;
    font-size: 1.08rem; margin: 0.2rem 0 0.6rem;
}
.rag-side-heading .ico { color: #d8a7ff; }

[data-testid="stSidebar"] [data-testid="stSelectbox"] label p {
    color: #e4d6f4 !important; font-size: 0.92rem;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: rgba(18, 8, 32, 0.55) !important;
    border: 1px solid rgba(200, 150, 255, 0.45) !important;
    border-radius: 12px !important;
    background-repeat: no-repeat; background-position: 12px center; background-size: 18px 18px;
    padding-left: 30px; min-height: 46px;
}
[data-testid="stSidebar"] [data-baseweb="select"] span,
[data-testid="stSidebar"] [data-baseweb="select"] div { color: #ffffff !important; }
[data-testid="stSidebar"] [data-baseweb="select"] svg { fill: #e9d5ff !important; color: #e9d5ff !important; }

/* dropdown list (rendered in a portal outside the sidebar) */
div[data-baseweb="popover"] > div, div[data-baseweb="popover"] ul,
div[data-baseweb="popover"] [role="listbox"] { background: #2a1542 !important; }
div[data-baseweb="popover"] li, div[data-baseweb="popover"] [role="option"],
div[data-baseweb="popover"] li div, div[data-baseweb="popover"] [role="option"] div {
    color: #f3eefb !important; background: transparent;
}
div[data-baseweb="popover"] li:hover, div[data-baseweb="popover"] [role="option"]:hover,
div[data-baseweb="popover"] [aria-selected="true"] { background: rgba(184, 102, 255, 0.28) !important; }

.rag-about { color: #e4d6f4; font-size: 0.9rem; line-height: 1.65; }
.rag-about a { color: #e9c6ff !important; text-decoration: underline; }
.rag-about small { display: block; margin-top: 0.7rem; color: #cdbbe6; font-size: 0.8rem; line-height: 1.55; }

/* clear chat button */
.st-key-clear_chat button {
    position: relative; justify-content: center; gap: 0.5rem; min-height: 48px;
    padding: 0.6rem 1rem 0.6rem 2.6rem;
    background: rgba(255, 255, 255, 0.07); color: #ffffff;
    border: 1px solid rgba(200, 150, 255, 0.45); border-radius: 12px;
    transition: all 0.2s ease;
}
.st-key-clear_chat button p { color: #ffffff !important; font-weight: 600; }
.st-key-clear_chat button::before {
    content: ""; position: absolute; left: 1.1rem; top: 50%; width: 18px; height: 18px;
    transform: translateY(-50%); background: #ffffff;
    -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat; -webkit-mask-size: contain; mask-size: contain;
}
.st-key-clear_chat button:hover {
    background: rgba(184, 102, 255, 0.25); border-color: #d8a7ff; transform: none;
}

/* ---------- hero ---------- */
.rag-hero {
    position: relative; overflow: hidden; isolation: isolate;
    min-height: clamp(380px, 32vw, 460px);
    display: flex; align-items: center;
    border-radius: 24px; margin: 0.2rem 0 1.8rem;
    background: radial-gradient(900px 400px at 85% 20%, rgba(168, 85, 247, 0.45), transparent 60%), #130a22;
    border: 1px solid var(--rag-border);
    box-shadow: 0 24px 60px rgba(70, 20, 120, 0.35);
}
.rag-hero-video {
    position: absolute; inset: 0; width: 100%; height: 100%;
    object-fit: cover; object-position: 72% 50%;
    z-index: 0; pointer-events: none; background: #130a22;
}
.rag-hero-overlay {
    position: absolute; inset: 0; z-index: 1; pointer-events: none;
    background:
        linear-gradient(90deg, rgba(16, 7, 30, 0.90) 0%, rgba(22, 9, 40, 0.66) 40%,
                        rgba(30, 10, 52, 0.12) 74%, rgba(30, 10, 52, 0) 100%),
        linear-gradient(0deg, rgba(16, 7, 30, 0.55) 0%, rgba(16, 7, 30, 0) 38%);
}
.rag-hero-content { position: relative; z-index: 2; padding: 2.4rem 2.6rem; max-width: 880px; }

.rag-eyebrow {
    display: flex; align-items: center; gap: 1rem; margin-bottom: 0.5rem;
    color: #cdb4ee; font-size: 1.25rem; font-weight: 600; letter-spacing: 0.14em;
}
.rag-eyebrow i {
    display: block; width: 92px; height: 2px; border-radius: 2px;
    background: linear-gradient(90deg, #b866ff, rgba(184, 102, 255, 0));
}
.rag-title {
    color: #ffffff; font-size: clamp(2.1rem, 4.3vw, 3.6rem); font-weight: 800;
    line-height: 1.08; letter-spacing: -0.02em; margin: 0;
}
.rag-subtitle {
    color: #e4d8f5; font-size: clamp(0.98rem, 1.5vw, 1.28rem); line-height: 1.5;
    margin: 0.9rem 0 1.7rem; max-width: 720px;
}
.rag-cards { display: flex; flex-wrap: wrap; gap: 0.9rem; }
.rag-card {
    display: flex; align-items: center; gap: 0.8rem; padding: 0.8rem 1.1rem;
    background: rgba(32, 14, 56, 0.58); border: 1px solid rgba(196, 148, 255, 0.30);
    border-radius: 14px; -webkit-backdrop-filter: blur(10px); backdrop-filter: blur(10px);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.06);
}
.rag-card .ico { width: 2rem; height: 2rem; }
.rag-card-text { display: flex; flex-direction: column; line-height: 1.25; }
.rag-card-text strong { color: #ffffff; font-size: 1.12rem; font-weight: 700; }
.rag-card-text span { color: #d9cdee; font-size: 0.86rem; }

/* ---------- suggestions ---------- */
.rag-section-title {
    display: flex; align-items: center; gap: 0.7rem; margin: 0.8rem 0 1rem;
    color: #ffffff; font-size: 1.55rem; font-weight: 700;
}
.rag-section-title .ico { width: 1.7rem; height: 1.7rem; }

div[data-testid="stButton"] > button {
    position: relative; width: 100%; justify-content: flex-start; text-align: left;
    min-height: 66px; padding: 0.9rem 3rem 0.9rem 3.6rem;
    background: rgba(255, 255, 255, 0.045); color: #f3eefb;
    border: 1px solid rgba(196, 148, 255, 0.32); border-radius: 18px;
    transition: all 0.2s ease;
}
div[data-testid="stButton"] > button > div { justify-content: flex-start; text-align: left; width: 100%; }
div[data-testid="stButton"] > button p {
    color: #f3eefb !important; font-size: 1.04rem; font-weight: 500; text-align: left;
}
div[data-testid="stButton"] > button:hover {
    background: rgba(184, 102, 255, 0.16); border-color: #c98dff; color: #ffffff;
    box-shadow: 0 8px 26px rgba(150, 70, 230, 0.28); transform: translateY(-1px);
}
div[data-testid="stButton"] > button:focus:not(:active) { border-color: #c98dff; color: #ffffff; }
[class*="st-key-example_"] button::before, [class*="st-key-example_"] button::after {
    content: ""; position: absolute; top: 50%; transform: translateY(-50%);
    -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat;
    -webkit-mask-position: center; mask-position: center; -webkit-mask-size: contain; mask-size: contain;
}
[class*="st-key-example_"] button::before {
    left: 1.2rem; width: 26px; height: 26px;
    background: linear-gradient(135deg, #f5d0fe 0%, #c084fc 60%, #a78bfa 100%);
}
[class*="st-key-example_"] button::after { right: 1.2rem; width: 20px; height: 20px; background: #d8c7ee; }

/* ---------- chat ---------- */
[data-testid="stChatMessage"] {
    background: rgba(255, 255, 255, 0.045); border: 1px solid var(--rag-border);
    border-radius: 18px; padding: 1.1rem 1.2rem; margin-bottom: 0.9rem; color: var(--rag-text);
}
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] span, [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
    color: var(--rag-text) !important;
}
[data-testid="stChatMessage"] a { color: #d8a7ff !important; text-decoration: underline; }
[data-testid="stChatMessageAvatarUser"], [data-testid="stChatMessageAvatarAssistant"] {
    background: rgba(184, 102, 255, 0.22); border-radius: 12px;
}

[data-testid="stExpander"] details {
    background: rgba(255, 255, 255, 0.04); border: 1px solid var(--rag-border); border-radius: 14px;
}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: #f3eefb !important; }
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] p { color: #efe6fa !important; }
[data-testid="stExpander"] a { color: #e0b4ff !important; }

/* ---------- chat input ---------- */
[data-testid="stBottom"], [data-testid="stBottom"] > div {
    background: linear-gradient(180deg, rgba(14, 7, 23, 0) 0%, rgba(14, 7, 23, 0.92) 45%) !important;
}
[data-testid="stBottomBlockContainer"] { max-width: 1450px; padding-bottom: 1.4rem; }

[data-testid="stChatInput"] { background: transparent !important; border: none !important; box-shadow: none !important; }
[data-testid="stChatInput"] > div {
    min-height: 64px; align-items: center; border-radius: 20px; border: 1.5px solid transparent;
    background:
        linear-gradient(#1b0f2e, #1b0f2e) padding-box,
        linear-gradient(90deg, #b45cf6 0%, #7c4dff 55%, #e879f9 100%) border-box;
    box-shadow: 0 0 0 4px rgba(168, 85, 247, 0.10), 0 14px 36px rgba(110, 40, 200, 0.28);
}
[data-testid="stChatInput"] textarea {
    color: #ffffff !important; -webkit-text-fill-color: #ffffff !important;
    background-color: transparent !important; font-size: 1.05rem;
    background-repeat: no-repeat; background-position: 16px center; background-size: 22px 22px;
    padding-left: 54px !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: #c9bbe0 !important; -webkit-text-fill-color: #c9bbe0 !important; opacity: 1 !important;
}
[data-testid="stChatInputSubmitButton"] {
    position: relative; width: 52px; height: 44px; border-radius: 13px; border: none;
    background: linear-gradient(135deg, #c15bf0 0%, #7c4dff 100%);
    box-shadow: 0 8px 20px rgba(124, 77, 255, 0.42);
}
[data-testid="stChatInputSubmitButton"] svg { display: none; }
[data-testid="stChatInputSubmitButton"]::after {
    content: ""; position: absolute; inset: 0; margin: auto; width: 22px; height: 22px; background: #ffffff;
    -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat;
    -webkit-mask-position: center; mask-position: center; -webkit-mask-size: contain; mask-size: contain;
}
[data-testid="stChatInputSubmitButton"]:hover { filter: brightness(1.12); }

/* ---------- responsive ---------- */
@media (max-width: 992px) {
    .rag-hero-content { padding: 2rem 1.8rem; }
    .rag-hero-video { object-position: 65% 50%; }
}
@media (max-width: 768px) {
    .block-container { padding: 1rem 0.9rem 7rem; }
    .rag-hero { min-height: 0; border-radius: 18px; }
    .rag-hero-overlay {
        background: linear-gradient(180deg, rgba(16, 7, 30, 0.82) 0%, rgba(20, 8, 36, 0.78) 100%);
    }
    .rag-hero-content { padding: 1.5rem 1.2rem; }
    .rag-eyebrow { font-size: 1rem; }
    .rag-eyebrow i { width: 56px; }
    .rag-cards { display: grid; grid-template-columns: 1fr 1fr; gap: 0.7rem; }
    .rag-card { padding: 0.65rem 0.8rem; gap: 0.6rem; }
    .rag-card .ico { width: 1.6rem; height: 1.6rem; }
    .rag-card-text strong { font-size: 1rem; }
    .rag-card-text span { font-size: 0.78rem; }
    .rag-section-title { font-size: 1.3rem; }
    div[data-testid="stButton"] > button { min-height: 56px; padding: 0.7rem 2.6rem 0.7rem 3.2rem; }
    div[data-testid="stButton"] > button p { font-size: 0.96rem; }
}
@media (max-width: 420px) {
    .rag-cards { grid-template-columns: 1fr; }
}
"""

st.markdown(
    "<style>" + CSS + "\n" + build_icon_css() + "</style>",
    unsafe_allow_html=True,
)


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
# ASSET PATHS
# ==================================================

LOGO = "assets/odoo-logo.webp"
VIDEO_PATH = Path("videos/odoo_hero.mp4")          # file stored in the GitHub repository
STATIC_VIDEO = Path("static/odoo_hero.mp4")        # optional faster delivery, see notes
ALL_APPS = "All Apps"


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    if os.path.exists(LOGO):
        st.image(LOGO, width=170)
    else:
        st.markdown('<div class="rag-brand-fallback">odoo</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="rag-nav-pill"><span class="ico ico-message-square"></span>Docs Assistant</div>'
        '<div class="rag-side-text">Your AI assistant for the official Odoo 20.0 documentation.</div>',
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        '<div class="rag-side-heading"><span class="ico ico-box"></span>Odoo Applications</div>',
        unsafe_allow_html=True,
    )

    labels = {label: gid for gid, label in kb.groups}

    choice = st.selectbox(
        "Select an application",
        [ALL_APPS] + list(labels),
    )

    group = None if choice == ALL_APPS else labels[choice]

    st.caption(
        "Choose an app to focus the search or use All Apps "
        "for general questions."
    )

    st.divider()

    st.markdown(
        '<div class="rag-side-heading"><span class="ico ico-info"></span>About</div>'
        '<div class="rag-about">Answers questions using official Odoo 20.0 documentation '
        'and provides references to the source pages.'
        '<small>Independent project. Not affiliated with or endorsed by Odoo S.A.<br>'
        'Content: <a href="https://github.com/odoo/documentation" target="_blank">'
        'Odoo Documentation</a> (CC BY-SA 4.0).</small></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div style="height:1.2rem"></div>', unsafe_allow_html=True)

    if st.button("Clear Chat", key="clear_chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# ==================================================
# HERO VIDEO SOURCE
# ==================================================

@st.cache_resource(show_spinner=False)
def hero_video_source():
    """Return the URL used inside <video><source>, or None if no video exists.

    1. If static file serving is enabled and static/odoo_hero.mp4 exists, the
       browser streams the file from /app/static/ (small page, fastest).
    2. Otherwise the repository file videos/odoo_hero.mp4 is read on the server and
       embedded as a base64 data-URI. This works on Streamlit Community Cloud
       without any extra configuration.
    """
    try:
        if STATIC_VIDEO.exists() and st.get_option("server.enableStaticServing"):
            return "app/static/odoo_hero.mp4"
    except Exception:
        pass

    if VIDEO_PATH.exists():
        encoded = base64.b64encode(VIDEO_PATH.read_bytes()).decode("ascii")
        return "data:video/mp4;base64," + encoded

    return None


# ==================================================
# STATISTICS
# ==================================================

try:
    n_pages = len({m["source_path"] for m in kb.meta})
    n_apps = len(kb.groups)
except Exception:
    n_pages, n_apps = 899, 62


# ==================================================
# HERO SECTION
# ==================================================

def build_hero_html(video_src, pages, apps):
    video = ""
    if video_src:
        video = (
            '<video class="rag-hero-video" autoplay muted loop playsinline preload="auto" '
            'disablepictureinpicture disableremoteplayback tabindex="-1" aria-hidden="true">'
            f'<source src="{video_src}" type="video/mp4"></video>'
        )

    cards = [
        ("book-open", f"{pages:,}", "Documentation Pages"),
        ("layers", f"{apps}", "Apps and Sections"),
        ("shield-check", "Cited", "Answers"),
        ("zap", "AI-Powered", "with RAG"),
    ]
    cards_html = "".join(
        '<div class="rag-card">'
        f'<span class="ico ico-grad ico-{icon}"></span>'
        f'<div class="rag-card-text"><strong>{top}</strong><span>{bottom}</span></div>'
        '</div>'
        for icon, top, bottom in cards
    )

    # One single line, no blank lines and no indentation: Markdown would turn
    # indented or blank-line-separated HTML into a code block.
    return (
        '<div class="rag-hero">'
        f'{video}'
        '<div class="rag-hero-overlay"></div>'
        '<div class="rag-hero-content">'
        '<div class="rag-eyebrow"><span>ODOO 20.0</span><i></i></div>'
        '<div class="rag-title" role="heading" aria-level="1">Documentation Assistant</div>'
        '<div class="rag-subtitle">Ask, Learn, and Get Answers from the Official '
        'Odoo 20.0 Documentation.</div>'
        f'<div class="rag-cards">{cards_html}</div>'
        '</div></div>'
    )


hero_src = hero_video_source()

if hero_src is None:
    st.warning(
        "Hero video not found. Add videos/odoo_hero.mp4 to the repository "
        "to show the animated header."
    )

st.markdown(build_hero_html(hero_src, n_pages, n_apps), unsafe_allow_html=True)


# ==================================================
# CHAT SESSION
# ==================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==================================================
# SUGGESTED QUESTIONS
# ==================================================

EXAMPLES = [
    "How do I add a discount on a quotation?",
    "How do I create a reordering rule?",
    "How do I set up delivery in two steps (pick and ship)?",
    "How do I request time off?",
]

clicked = None

if not st.session_state.messages:

    st.markdown(
        '<div class="rag-section-title"><span class="ico ico-grad ico-sparkles"></span>'
        'Try a Question</div>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2, gap="medium")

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
