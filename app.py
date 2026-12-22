
import os
import streamlit as st

from rag_core import (
    KnowledgeBase,
    make_llm,
    make_rewriter,
    answer_question,
)

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Odoo 20.0 | Documentation Assistant",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# CONFIGURATION
# =========================================================

VIDEO_PATH = "videos/odoo_hero.mp4"

APP_OPTIONS = [
    "All apps",
    "Accounting",
    "AI",
    "Appointments",
    "Appraisals",
    "Approvals",
    "Attendances",
    "Barcode",
    "Blog",
    "Calendar",
    "CRM",
    "Dashboards",
    "Data Cleaning",
    "Discuss",
    "Documents",
    "eCommerce",
    "eLearning",
    "Email Marketing",
    "Employees",
    "ESG",
    "Events",
    "Expenses",
    "Fleet",
    "Forum",
    "Frontdesk",
    "General settings and administration",
    "Helpdesk",
    "Inventory",
    "IoT",
    "Knowledge",
    "Live Chat",
    "Lunch",
    "Maintenance",
    "Manufacturing",
    "Marketing Automation",
    "Marketing Card",
    "Payment providers",
    "Payroll",
    "Phone",
    "Planning",
    "PLM",
    "Point of Sale",
    "Project",
    "Purchase",
    "Quality",
    "Recruitment",
    "Referrals",
    "Rental",
    "Repairs",
    "Sales",
    "Sign",
    "SMS Marketing",
    "Social Marketing",
    "Spreadsheet",
    "Studio",
    "Subscriptions",
    "Surveys",
    "Time Off",
    "Timesheets",
    "To-do",
    "Website",
    "WhatsApp",
]

SUGGESTIONS = [
    ("🏷️", "How do I add a discount on a quotation?"),
    ("📦", "How do I create a reordering rule?"),
    ("🚚", "How do I set up delivery in two steps?"),
    ("📅", "How do I request time off?"),
]

# =========================================================
# PREMIUM DARK THEME
# =========================================================

st.markdown(
    """
<style>
:root {
    --bg: #10091C;
    --panel: #21142F;
    --panel2: #2B1B3D;
    --purple: #B45CFF;
    --pink: #E879F9;
    --white: #F8F4FF;
    --muted: #C3B4D2;
    --border: rgba(210, 145, 255, .22);
}

html, body, [class*="css"] {
    font-family: Inter, Arial, sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 75% 0%, #35134E 0%, transparent 42%),
        linear-gradient(135deg, #10091C, #160B25 55%, #10091C);
    color: var(--white);
}

[data-testid="stHeader"] {
    background: transparent;
}

#MainMenu, footer, [data-testid="stDecoration"] {
    visibility: hidden;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.4rem;
    padding-bottom: 3rem;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #32183F, #21112F 65%, #170C22);
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] * {
    color: var(--white);
}

[data-testid="stSidebar"] hr {
    border-color: var(--border);
}

.sidebar-brand {
    padding: 12px 4px 22px;
}

.sidebar-logo {
    font-size: 38px;
    font-weight: 800;
    letter-spacing: -2px;
    margin-bottom: 25px;
}

.sidebar-logo span {
    color: #D88AFF;
}

.sidebar-heading {
    font-size: 17px;
    font-weight: 750;
    margin-bottom: 9px;
}

.sidebar-description {
    color: var(--muted);
    font-size: 14px;
    line-height: 1.7;
}

.sidebar-section {
    font-size: 16px;
    font-weight: 750;
    margin-top: 20px;
    margin-bottom: 12px;
}

/* SIDEBAR INPUTS */

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #352244;
    border: 1px solid #A65AE1;
    border-radius: 10px;
}

[data-testid="stSidebar"] .stButton button {
    background: #382347;
    color: white;
    border: 1px solid #A65AE1;
    border-radius: 10px;
    min-height: 44px;
    font-weight: 650;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: #66318A;
    border-color: #D88AFF;
}

/* HERO VIDEO */

.hero-container {
    position: relative;
    width: 100%;
    height: clamp(310px, 34vw, 490px);
    overflow: hidden;
    border-radius: 20px;
    border: 1px solid rgba(211, 139, 255, .35);
    background: #160B25;
    box-shadow: 0 15px 55px rgba(0, 0, 0, .35);
}

.hero-container video {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center;
    display: block;
}

.hero-overlay {
    position: absolute;
    inset: 0;
    background: linear-gradient(
        90deg,
        rgba(15, 7, 27, .76) 0%,
        rgba(15, 7, 27, .47) 48%,
        rgba(15, 7, 27, .04) 100%
    );
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: clamp(22px, 4vw, 58px);
    pointer-events: none;
}

.hero-kicker {
    color: #E4A7FF;
    font-size: 14px;
    font-weight: 800;
    letter-spacing: 3px;
    margin-bottom: 13px;
}

.hero-title {
    color: white;
    font-size: clamp(30px, 4vw, 58px);
    line-height: 1.08;
    font-weight: 850;
    letter-spacing: -1.8px;
    max-width: 720px;
    margin-bottom: 16px;
}

.hero-subtitle {
    color: #F0E6FA;
    font-size: clamp(14px, 1.3vw, 18px);
    line-height: 1.6;
    max-width: 650px;
}

/* STATISTICS */

.stats-row {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
    margin-top: 23px;
    margin-bottom: 32px;
}

.stat-card {
    display: flex;
    align-items: center;
    gap: 13px;
    padding: 17px 15px;
    min-height: 77px;
    border-radius: 13px;
    background: rgba(54, 34, 76, .65);
    border: 1px solid var(--border);
    backdrop-filter: blur(10px);
}

.stat-icon {
    font-size: 26px;
    color: #E18BFF;
}

.stat-value {
    font-size: 21px;
    font-weight: 800;
    color: white;
}

.stat-label {
    font-size: 12px;
    color: #D5C4E4;
    line-height: 1.4;
}

/* SECTION HEADINGS */

.section-title {
    font-size: 25px;
    font-weight: 800;
    color: white;
    margin-top: 12px;
    margin-bottom: 18px;
}

.section-subtitle {
    color: var(--muted);
    font-size: 14px;
    margin-top: -10px;
    margin-bottom: 18px;
}

/* SUGGESTION BUTTONS */

div[data-testid="stHorizontalBlock"] .stButton button {
    width: 100%;
}

.suggestion-button .stButton button {
    min-height: 65px;
    text-align: left;
    padding: 13px 17px;
    background: linear-gradient(135deg, #2A1B3A, #21162F);
    color: #F8F4FF;
    border: 1px solid rgba(207, 151, 255, .28);
    border-radius: 13px;
    font-size: 14px;
    font-weight: 600;
}

.suggestion-button .stButton button:hover {
    border-color: #D88AFF;
    background: #39224D;
}

/* QUESTION INPUT */

.stTextInput input {
    background: #281A38 !important;
    color: white !important;
    border: 1px solid #A95AE0 !important;
    border-radius: 12px !important;
    min-height: 54px;
    font-size: 15px;
}

.stTextInput input::placeholder {
    color: #C5B4D2 !important;
}

.stButton button[kind="primary"] {
    background: linear-gradient(135deg, #C15CF4, #8739CE);
    color: white;
    border: none;
    border-radius: 11px;
    min-height: 45px;
    font-weight: 750;
}

.stButton button[kind="primary"]:hover {
    background: linear-gradient(135deg, #D47AFF, #9D4BE0);
}

/* ANSWERS */

.answer-card {
    background: rgba(42, 27, 58, .8);
    border: 1px solid var(--border);
    border-radius: 15px;
    padding: 20px;
    margin-top: 16px;
    line-height: 1.75;
}

.stChatMessage {
    background: rgba(43, 27, 61, .72);
    border: 1px solid var(--border);
    border-radius: 13px;
}

/* RESPONSIVE */

@media (max-width: 850px) {
    .stats-row {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .hero-container {
        height: 340px;
    }

    .hero-overlay {
        padding: 22px;
    }
}

@media (max-width: 480px) {
    .stats-row {
        grid-template-columns: 1fr 1fr;
        gap: 8px;
    }

    .stat-card {
        padding: 10px;
        gap: 7px;
    }

    .stat-value {
        font-size: 17px;
    }

    .stat-label {
        font-size: 10px;
    }
}
</style>
""",
    unsafe_allow_html=True,
)

# =========================================================
# SESSION STATE
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = ""

# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-logo">odoo<span>.</span></div>
            <div class="sidebar-heading">📘 Docs Assistant</div>
            <div class="sidebar-description">
                Your AI assistant for the official
                <b>Odoo 20.0</b> user documentation.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-section">▦ Odoo Applications</div>',
        unsafe_allow_html=True,
    )

    selected_app = st.selectbox(
        "Select an application",
        APP_OPTIONS,
        index=0,
        key="selected_app",
    )

    st.caption(
        "Choose an app to focus the documentation search. "
        "Use All apps for general questions."
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-section">ⓘ About</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="sidebar-description">
            Answers questions using official Odoo 20.0 documentation
            and provides references to the source pages.
            <br><br>
            Independent project. Not affiliated with or endorsed by Odoo S.A.
            <br><br>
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
        <div style="margin-top:22px;color:#BDAACD;font-size:11px;text-align:center;">
            ODOO 20.0 DOCUMENTATION ASSISTANT
        </div>
        """,
        unsafe_allow_html=True,
    )

# =========================================================
# VIDEO HERO
# =========================================================

if os.path.exists(VIDEO_PATH):
    with open(VIDEO_PATH, "rb") as video_file:
        import base64
        video_base64 = base64.b64encode(video_file.read()).decode("utf-8")

    st.markdown(
        f"""
        <div class="hero-container">
            <video autoplay muted loop playsinline preload="auto">
                <source src="data:video/mp4;base64,{video_base64}" type="video/mp4">
            </video>

            <div class="hero-overlay">
                <div class="hero-kicker">ODOO 20.0</div>
                <div class="hero-title">Documentation Assistant</div>
                <div class="hero-subtitle">
                    Ask, Learn, and Get Answers from the Official
                    Odoo 20.0 Documentation.
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.error(
        "Hero video not found. Please check that "
        "'videos/odoo_hero.mp4' exists in the project."
    )

# =========================================================
# STATISTICS
# =========================================================

st.markdown(
    """
    <div class="stats-row">
        <div class="stat-card">
            <div class="stat-icon">▤</div>
            <div>
                <div class="stat-value">899</div>
                <div class="stat-label">Documentation Pages</div>
            </div>
        </div>

        <div class="stat-card">
            <div class="stat-icon">▱</div>
            <div>
                <div class="stat-value">62</div>
                <div class="stat-label">Apps and Sections</div>
            </div>
        </div>

        <div class="stat-card">
            <div class="stat-icon">♢</div>
            <div>
                <div class="stat-value">Cited</div>
                <div class="stat-label">Answers</div>
            </div>
        </div>

        <div class="stat-card">
            <div class="stat-icon">ϟ</div>
            <div>
                <div class="stat-value">AI-Powered</div>
                <div class="stat-label">Retrieval Augmented Generation</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# SUGGESTED QUESTIONS
# =========================================================

st.markdown(
    '<div class="section-title">✦ Explore Odoo Documentation</div>',
    unsafe_allow_html=True,
)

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

# =========================================================
# QUESTION INPUT
# =========================================================

st.markdown("<br>", unsafe_allow_html=True)

with st.form("question_form", clear_on_submit=True):
    input_col, button_col = st.columns([8, 1])

    with input_col:
        question_input = st.text_input(
            "Ask your question",
            placeholder="Ask your question about Odoo 20.0...",
            label_visibility="collapsed",
        )

    with button_col:
        submitted = st.form_submit_button(
            "➤ Ask",
            type="primary",
            use_container_width=True,
        )

if submitted and question_input.strip():
    st.session_state.pending_question = question_input.strip()

# =========================================================
# INITIALIZE RAG
# =========================================================

@st.cache_resource
def load_rag():
    api_key = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY"))

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from Streamlit secrets.")

    kb = KnowledgeBase()
    llm = make_llm(api_key)
    rewriter = make_rewriter(api_key)

    return kb, llm, rewriter


# =========================================================
# ANSWER QUESTION
# =========================================================

if st.session_state.pending_question:
    question = st.session_state.pending_question
    st.session_state.pending_question = ""

    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    try:
        with st.spinner("Searching Odoo documentation and preparing your answer..."):
            kb, llm, rewriter = load_rag()

            result = answer_question(
                question=question,
                kb=kb,
                llm=llm,
                app_filter=(
                    None if selected_app == "All apps"
                    else selected_app
                ),
                rewriter=rewriter,
            )

        if isinstance(result, str):
            answer = result
        else:
            answer = str(result)

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

    except Exception as error:
        st.error(f"Unable to generate an answer: {error}")

# =========================================================
# CHAT HISTORY
# =========================================================

if st.session_state.messages:
    st.markdown(
        '<div class="section-title">Conversation</div>',
        unsafe_allow_html=True,
    )

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# =========================================================
# FOOTER
# =========================================================

st.markdown(
    """
    <div style="
        margin-top:55px;
        padding:20px 0;
        border-top:1px solid rgba(210,145,255,.18);
        text-align:center;
        color:#BDAACD;
        font-size:12px;">
        Odoo 20.0 Documentation Assistant
        <br>
        Built with Retrieval Augmented Generation
    </div>
    """,
    unsafe_allow_html=True,
)
