"""Streamlit interface for PhishShield."""

import sqlite3

import streamlit as st

import backend
import db
from ai import GeminiConfigurationError, GeminiServiceError


def render_messages(messages: list[dict[str, object]]) -> None:
    for message in messages:
        role = str(message["role"])
        with st.chat_message(role):
            st.text(str(message["content"]))
            sources = message.get("sources", [])
            if isinstance(sources, list) and sources:
                st.caption("Sources: " + ", ".join(str(source) for source in sources))


st.set_page_config(page_title="PhishShield", layout="wide", initial_sidebar_state="expanded")

st.markdown(
    """
    <style>
    :root {
        --ps-bg: #090d1a;
        --ps-panel: #12182a;
        --ps-panel-2: #171e32;
        --ps-border: rgba(154, 173, 222, 0.12);
        --ps-cyan: #40d4df;
        --ps-blue: #5d7cff;
        --ps-purple: #9d67df;
        --ps-pink: #ed6ca8;
        --ps-text: #edf2ff;
        --ps-muted: #929bb5;
    }

    .stApp {
        background:
            radial-gradient(circle at 82% 10%, rgba(123, 79, 182, 0.10), transparent 28rem),
            linear-gradient(145deg, #080d19 0%, #0d1324 60%, #090d1a 100%);
        color: var(--ps-text);
        font-family: "Segoe UI", Arial, sans-serif;
    }

    .block-container {
        max-width: 1180px;
        padding-top: 18px;
        padding-bottom: 3rem;
    }

    header[data-testid="stHeader"] {
        background: rgba(8, 13, 25, 0.72);
        border-bottom: 1px solid var(--ps-border);
        backdrop-filter: blur(12px);
    }

    .top-nav {
        width: 100vw;
        margin-left: calc(50% - 50vw);
        height: 66px;
        padding: 0 calc((100vw - 1120px) / 2);
        box-sizing: border-box;
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: rgba(10, 14, 28, 0.96);
        border-bottom: 1px solid var(--ps-border);
        color: var(--ps-text);
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.22);
    }

    .nav-brand,
    .nav-links {
        display: flex;
        align-items: center;
        gap: 18px;
    }

    .brand-name {
        font-size: 1.55rem;
        font-weight: 800;
        letter-spacing: -0.02em;
    }

    .nav-tagline,
    .nav-links span {
        color: #aeb8d3;
        font-size: 0.92rem;
    }

    .nav-links span {
        font-weight: 650;
    }

    .nav-shield {
        width: 46px;
        height: 46px;
        display: grid;
        place-items: center;
        border-radius: 15px;
        background: linear-gradient(145deg, #263354, #11182b);
        border: 1px solid rgba(135, 166, 235, 0.22);
        box-shadow: 8px 10px 22px rgba(0, 0, 0, 0.38),
                    inset 3px 3px 8px rgba(166, 196, 255, 0.12),
                    inset -5px -6px 10px rgba(3, 7, 18, 0.48);
        font-size: 1.45rem;
        transform: perspective(90px) rotateY(-7deg) rotateX(4deg);
    }

    .resource-button {
        border: 1px solid rgba(165, 111, 226, 0.28);
        border-radius: 999px;
        padding: 8px 13px;
        background: linear-gradient(135deg, rgba(93, 124, 255, 0.18), rgba(210, 91, 201, 0.16));
        box-shadow: inset 0 1px rgba(255, 255, 255, 0.10);
    }

    .hero {
        min-height: 150px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 24px;
        padding: 26px 28px;
        margin: 18px 0 14px;
        border: 1px solid var(--ps-border);
        border-radius: 18px;
        background:
            linear-gradient(135deg, rgba(20, 27, 48, 0.98), rgba(18, 23, 43, 0.86)),
            radial-gradient(circle at 90% 20%, rgba(153, 100, 220, 0.2), transparent);
        box-shadow: 0 18px 38px rgba(0, 0, 0, 0.20);
    }

    .hero h1 {
        color: var(--ps-text);
        margin: 0 0 3px 0;
        font-size: 2.55rem;
        line-height: 1;
        letter-spacing: -0.035em;
    }

    .hero p {
        color: var(--ps-muted);
        margin: 0;
        font-size: 1.02rem;
        line-height: 1.55;
    }

    .hero .tagline {
        color: var(--ps-cyan);
        font-size: 1.48rem;
        font-weight: 800;
        display: block;
        margin-bottom: 4px;
    }

    .hero-tip {
        min-width: 330px;
        display: flex;
        align-items: center;
        gap: 14px;
        border: 1px solid rgba(144, 165, 215, 0.14);
        border-radius: 14px;
        padding: 16px 18px;
        background: rgba(22, 29, 50, 0.82);
        box-shadow: 10px 14px 28px rgba(0, 0, 0, 0.22);
    }

    .tip-shield {
        width: 58px;
        height: 58px;
        flex: 0 0 58px;
        display: grid;
        place-items: center;
        border-radius: 18px;
        color: #ffffff;
        background: linear-gradient(145deg, #6c82dd, #263653);
        box-shadow: 9px 12px 22px rgba(0, 0, 0, 0.34),
                    inset 4px 4px 8px rgba(255, 255, 255, 0.12),
                    inset -5px -6px 9px rgba(5, 10, 27, 0.42);
        font-size: 1.7rem;
        transform: perspective(100px) rotateY(-8deg);
    }

    .hero-tip strong {
        color: var(--ps-text);
        display: block;
        margin-bottom: 3px;
    }

    .hero-tip span {
        color: var(--ps-muted);
        font-size: 0.86rem;
    }

    .section-card {
        border: 1px solid var(--ps-border);
        border-radius: 16px;
        padding: 1.2rem 1.25rem;
        margin: 0.75rem 0;
        background: rgba(10, 15, 29, 0.48);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.14);
        color: #dfe7f7;
    }

    [data-testid="stTabs"] [role="tablist"] {
        gap: 0.35rem;
        background: rgba(16, 22, 40, 0.92);
        border-radius: 12px;
        padding: 5px;
        border: 1px solid var(--ps-border);
    }

    [data-testid="stTabs"] [role="tab"] {
        border-radius: 10px;
        padding: 0.65rem 1rem;
        color: #9fa8c2;
        flex: 1;
        font-weight: 700;
    }

    [data-testid="stTabs"] [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(93, 124, 255, 0.22), rgba(65, 194, 210, 0.12));
        color: #edf3ff;
        border-bottom: 2px solid var(--ps-cyan);
        box-shadow: 0 7px 18px rgba(0, 0, 0, 0.16);
    }

    [data-testid="stForm"] {
        border: 1px solid var(--ps-border);
        border-radius: 16px;
        padding: 1.2rem;
        background: linear-gradient(145deg, rgba(19, 25, 44, 0.96), rgba(14, 20, 37, 0.96));
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.18);
    }

    [data-testid="stChatInput"] {
        border-radius: 14px;
    }

    [data-testid="stChatMessage"] {
        border: 1px solid var(--ps-border);
        border-radius: 14px;
        padding: 0.35rem 0.5rem;
        background: rgba(18, 24, 42, 0.92);
        margin-bottom: 0.55rem;
    }

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] span,
    .stMarkdown, .stCaption {
        color: #dce4f7;
    }

    label, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: var(--ps-text) !important;
    }

    textarea, input {
        background: #0e1424 !important;
        color: #edf2ff !important;
        border-color: rgba(145, 170, 222, 0.18) !important;
    }

    .analysis-card {
        border: 1px solid var(--ps-border);
        border-left: 5px solid #de5d78;
        border-radius: 14px;
        padding: 18px 20px;
        margin: 8px 0 14px;
        background: linear-gradient(145deg, rgba(20, 27, 48, 0.98), rgba(15, 21, 38, 0.98));
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.22);
    }

    .analysis-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 16px;
        margin-top: 12px;
    }

    .analysis-grid > div {
        border: 1px solid var(--ps-border);
        border-radius: 10px;
        padding: 12px 14px;
        background: rgba(10, 15, 29, 0.48);
    }

    .risk-pill {
        display: inline-block;
        border-radius: 999px;
        padding: 0.42rem 0.78rem;
        color: #ffffff;
        font-weight: 700;
        background: var(--phishshield-blue);
    }

    .risk-low { background: #18856a; }
    .risk-medium { background: #b56a00; }
    .risk-high { background: #bd3545; }
    .risk-unknown { background: #5d6a78; }

    div[data-testid="stAlert"] {
        border-radius: 12px;
    }

    .advisory-notice {
        border: 1px solid rgba(95, 169, 205, 0.18);
        border-radius: 12px;
        padding: 12px 14px;
        background: linear-gradient(90deg, rgba(48, 82, 120, 0.24), rgba(24, 38, 67, 0.20));
        color: #b9c8df;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1323 0%, #090d1a 100%);
        border-right: 1px solid var(--ps-border);
    }

    [data-testid="stSidebar"] * {
        color: #dce5f7;
    }

    .dashboard-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 10px;
        margin: 12px 0;
    }

    .dashboard-metric,
    .activity-panel,
    .threat-panel {
        border: 1px solid var(--ps-border);
        border-radius: 14px;
        background: linear-gradient(145deg, rgba(20, 27, 48, 0.95), rgba(13, 19, 35, 0.95));
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.16);
    }

    .dashboard-metric {
        min-height: 92px;
        padding: 14px 16px;
    }

    .dashboard-metric .metric-label {
        color: #96a2bd;
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }

    .dashboard-metric .metric-value {
        color: #f2f5ff;
        font-size: 1.42rem;
        font-weight: 800;
        margin-top: 8px;
    }

    .dashboard-metric .metric-note {
        color: #72cbb7;
        font-size: 0.72rem;
        margin-top: 4px;
    }

    .insight-grid {
        display: grid;
        grid-template-columns: 1.5fr 1fr;
        gap: 12px;
        margin: 12px 0;
    }

    .threat-panel,
    .activity-panel {
        min-height: 250px;
        padding: 14px;
    }

    .panel-heading {
        color: #edf2ff;
        font-size: 0.82rem;
        font-weight: 800;
        margin-bottom: 10px;
    }

    .threat-map {
        height: 214px;
        border-radius: 10px;
        background:
            linear-gradient(rgba(95, 138, 198, 0.05) 1px, transparent 1px),
            linear-gradient(90deg, rgba(95, 138, 198, 0.05) 1px, transparent 1px),
            radial-gradient(circle at 50% 48%, rgba(229, 77, 104, 0.12), transparent 22%);
        background-size: 24px 24px, 24px 24px, 100% 100%;
        display: grid;
        place-items: center;
        overflow: hidden;
    }

    .threat-map svg {
        width: 92%;
        height: 190px;
        opacity: 0.9;
    }

    .activity-row {
        display: grid;
        grid-template-columns: 28px 1fr;
        gap: 9px;
        align-items: center;
        padding: 8px 0;
        border-bottom: 1px solid rgba(154, 173, 222, 0.09);
    }

    .activity-row:last-child {
        border-bottom: 0;
    }

    .activity-icon {
        width: 28px;
        height: 28px;
        display: grid;
        place-items: center;
        border-radius: 8px;
        color: #72d5df;
        background: rgba(64, 212, 223, 0.08);
        font-size: 0.72rem;
    }

    .activity-name {
        color: #edf2ff;
        font-size: 0.76rem;
    }

    .activity-detail {
        color: #8f9bb6;
        font-size: 0.68rem;
        margin-top: 2px;
    }

    .stButton button,
    .stFormSubmitButton button {
        border-radius: 12px;
        border: 0;
        background: linear-gradient(135deg, #6679df, #a55fd3);
        color: #ffffff;
        font-weight: 700;
        padding: 0.55rem 1.2rem;
        box-shadow: 0 7px 18px rgba(24, 119, 201, 0.22);
    }

    @media (max-width: 640px) {
        .block-container {
            padding: 1rem 0.65rem 2rem 0.65rem;
        }

        .top-nav {
            height: 62px;
            padding: 0 12px;
        }

        .nav-tagline,
        .nav-links span:not(.resource-button) {
            display: none;
        }

        .brand-name {
            font-size: 1.25rem;
        }

        .nav-shield {
            width: 40px;
            height: 40px;
        }

        .hero {
            padding: 1.1rem;
            border-radius: 16px;
            align-items: flex-start;
        }

        .hero h1 {
            font-size: 1.75rem;
        }

        .hero-tip {
            display: none;
        }

        .hero .tagline {
            font-size: 1.12rem;
        }

        [data-testid="stTabs"] [role="tab"] {
            padding: 0.55rem 0.35rem;
            font-size: 0.88rem;
        }

        .analysis-grid {
            grid-template-columns: 1fr;
        }

        .dashboard-grid,
        .insight-grid {
            grid-template-columns: 1fr;
        }

        .threat-panel {
            min-height: 220px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

try:
    db.initialize_database(db.DB_PATH)
    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = backend.start_conversation()
except sqlite3.Error as error:
    st.error(f"Could not initialize the local database: {error}")
    st.stop()

st.markdown(
    """
    <div class="top-nav">
        <div class="nav-brand">
            <div class="nav-shield">&#128737;</div>
            <span class="brand-name">PhishShield</span>
        </div>
        <div class="nav-tagline">Check before you click.</div>
        <div class="nav-links">
            <span>Home</span>
            <span>About</span>
            <span>Tips</span>
            <span class="resource-button">&#128737;&nbsp; Security Resources</span>
        </div>
    </div>
    <div class="hero">
        <div>
            <h1>PhishShield</h1>
            <span class="tagline">Check before you click.</span>
            <p>An educational phishing-awareness assistant to help you spot scams and stay safe online.</p>
        </div>
        <div class="hero-tip">
            <div class="tip-shield">&#128274;</div>
            <div>
                <strong>Think. Verify. Stay Safe.</strong>
                <span>Don't fall for phishing scams!</span>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    """
    <div class="advisory-notice">
        <strong>&#9432;&nbsp; Advisory use only:</strong>
        results may be wrong and do not prove that a message or URL is safe or malicious.
        Submitted URLs are treated as text and are not opened.
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## CY / FOCUS")
    st.caption("PhishShield security desk")
    st.markdown("---")
    st.markdown("**New review**")
    st.markdown("Dashboard")
    st.markdown("Knowledge chat")
    st.markdown("History")
    st.markdown("---")
    st.caption("Advisory educational service")

st.markdown(
    """
    <div class="dashboard-grid">
        <div class="dashboard-metric">
            <div class="metric-label">Text reviews</div>
            <div class="metric-value">Advisory</div>
            <div class="metric-note">No destination scanning</div>
        </div>
        <div class="dashboard-metric">
            <div class="metric-label">Knowledge base</div>
            <div class="metric-value">Local</div>
            <div class="metric-note">3 source documents</div>
        </div>
        <div class="dashboard-metric">
            <div class="metric-label">AI service</div>
            <div class="metric-value">Gemini</div>
            <div class="metric-note">Live availability varies</div>
        </div>
        <div class="dashboard-metric">
            <div class="metric-label">Privacy mode</div>
            <div class="metric-value">Local</div>
            <div class="metric-note">URLs remain text only</div>
        </div>
    </div>
    <div class="insight-grid">
        <div class="threat-panel">
            <div class="panel-heading">Advisory signal map</div>
            <div class="threat-map">
                <svg viewBox="0 0 700 220" aria-label="Decorative advisory signal map">
                    <g fill="none" stroke="#40577b" stroke-width="1">
                        <path d="M40 180 C180 20, 250 210, 350 95 S560 190,660 42"/>
                        <path d="M80 50 C190 190, 300 40, 420 170 S560 40,620 130"/>
                        <path d="M180 110 C260 170, 330 30, 510 120"/>
                    </g>
                    <g>
                        <circle cx="80" cy="50" r="7" fill="#ef6d79" opacity=".78"/>
                        <circle cx="180" cy="110" r="10" fill="#ef4d5f" opacity=".45"/>
                        <circle cx="350" cy="95" r="13" fill="#ff5968" opacity=".32"/>
                        <circle cx="420" cy="170" r="9" fill="#ed8b68" opacity=".66"/>
                        <circle cx="510" cy="120" r="18" fill="#ea4d5d" opacity=".28"/>
                        <circle cx="620" cy="130" r="7" fill="#ef6d79" opacity=".72"/>
                        <circle cx="660" cy="42" r="11" fill="#ef4d5f" opacity=".38"/>
                    </g>
                </svg>
            </div>
        </div>
        <div class="activity-panel">
            <div class="panel-heading">Recent activity</div>
            <div class="activity-row">
                <div class="activity-icon">&#128269;</div>
                <div><div class="activity-name">Text analysis ready</div><div class="activity-detail">Advisory local review</div></div>
            </div>
            <div class="activity-row">
                <div class="activity-icon">&#128172;</div>
                <div><div class="activity-name">Document chat available</div><div class="activity-detail">Local knowledge retrieval</div></div>
            </div>
            <div class="activity-row">
                <div class="activity-icon">&#128190;</div>
                <div><div class="activity-name">History workspace</div><div class="activity-detail">Saved on this device</div></div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

check_tab, chat_tab, history_tab = st.tabs(
    ["✉  Check a message", "💬  Ask PhishShield", "◷  History"]
)

with check_tab:
    with st.form("message_analysis_form"):
        analysis_text = st.text_area(
            "Enter a message or URL to analyze",
            max_chars=backend.MAX_TEXT_LENGTH,
            height=180,
            help=(
                "Paste text only. Do not include passwords, one-time codes, "
                "or payment details."
            ),
        )
        analyze_clicked = st.form_submit_button("Analyze text")

    if analyze_clicked:
        try:
            analysis = backend.analyze_suspicious_content(analysis_text)
        except ValueError as error:
            st.error(str(error))
        else:
            st.markdown('<div class="analysis-card">', unsafe_allow_html=True)
            st.subheader("Advisory analysis")
            risk_level = str(analysis["risk_level"]).lower()
            st.markdown(
                f'<span class="risk-pill risk-{risk_level}">'
                f'Advisory risk: {analysis["risk_level"]}</span>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="section-card"><strong>{analysis["summary"]}</strong></div>',
                unsafe_allow_html=True,
            )

            st.markdown('<div class="analysis-grid">', unsafe_allow_html=True)
            observed_column, steps_column = st.columns(2)
            with observed_column:
                st.markdown("**Observed indicators**")
                indicators = analysis["indicators"]
                if indicators:
                    for indicator in indicators:
                        st.markdown(f"- {indicator}")
                else:
                    st.write(
                        "No configured warning signs were detected. This does not "
                        "establish that the message is safe."
                    )

            with steps_column:
                st.markdown("**Recommended next steps**")
                for recommendation in analysis["recommendations"]:
                    st.markdown(f"- {recommendation}")
            st.markdown('</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

with chat_tab:
    st.header("Ask PhishShield")
    st.caption(
        "Ask about phishing warning signs or ways to verify an unexpected request."
    )
    prompt = st.chat_input(
        "Type a phishing-awareness question",
        max_chars=backend.MAX_TEXT_LENGTH,
    )
    if prompt:
        try:
            backend.ask_phishshield(
                prompt,
                conversation_id=st.session_state.conversation_id,
            )
        except (GeminiConfigurationError, GeminiServiceError, ValueError) as error:
            st.error(str(error))
        except sqlite3.Error as error:
            st.error(f"SQLite could not save the chat: {error}")

    try:
        messages = backend.get_conversation_messages(
            st.session_state.conversation_id
        )
    except sqlite3.Error as error:
        st.error(f"SQLite could not load this conversation: {error}")
    else:
        if messages:
            render_messages(messages)
        else:
            st.info(
                "No messages yet. Ask about common phishing warning signs or "
                "how to verify an unexpected request."
            )

with history_tab:
    st.header("History")
    try:
        conversations = backend.get_recent_conversations()
    except sqlite3.Error as error:
        st.error(f"SQLite could not load conversation history: {error}")
    else:
        if not conversations:
            st.info(
                "No saved conversations yet. Your chat will appear here after "
                "you send a message."
            )
        else:
            conversation_ids = [str(item["id"]) for item in conversations]
            labels = {
                str(item["id"]): f'{item["created_at"]} ({str(item["id"])[:8]})'
                for item in conversations
            }
            selected_id = st.selectbox(
                "Choose a conversation",
                conversation_ids,
                format_func=lambda conversation_id: labels[conversation_id],
            )
            try:
                selected_messages = backend.get_conversation_messages(selected_id)
            except sqlite3.Error as error:
                st.error(f"SQLite could not load the selected conversation: {error}")
            else:
                if selected_messages:
                    render_messages(selected_messages)
                else:
                    st.info("This conversation has no messages yet.")
