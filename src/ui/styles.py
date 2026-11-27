"""Custom CSS and Aesthetic Design System for SQLGPT."""

CUSTOM_CSS = """
<style>
/* ── Fonts ──────────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Global reset ───────────────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* ── App background ─────────────────────────────────────────────────── */
.stApp {
    background: linear-gradient(135deg, #060B14 0%, #0D1B2A 50%, #0A1628 100%);
    min-height: 100vh;
}

/* ── Sidebar ────────────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #060B14 0%, #0D1521 100%);
    border-right: 1px solid rgba(99, 179, 237, 0.08);
}
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: #CBD5E1;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}
section[data-testid="stSidebar"] .stTextInput input {
    background: rgba(15, 23, 42, 0.8);
    border: 1px solid rgba(99, 179, 237, 0.15);
    border-radius: 8px;
    color: #E2E8F0;
    font-size: 0.85rem;
}
section[data-testid="stSidebar"] .stTextInput input:focus {
    border-color: rgba(99, 179, 237, 0.5);
    box-shadow: 0 0 0 3px rgba(99, 179, 237, 0.08);
}
section[data-testid="stSidebar"] .stSelectbox > div > div {
    background: rgba(15, 23, 42, 0.8);
    border: 1px solid rgba(99, 179, 237, 0.15);
    border-radius: 8px;
    color: #E2E8F0;
}
section[data-testid="stSidebar"] .stExpander {
    background: rgba(15, 23, 42, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.04);
    border-radius: 10px;
}

/* ── Badges (header) ────────────────────────────────────────────────── */
.sqlgpt-badge {
    display: inline-block;
    padding: 4px 12px;
    margin-right: 6px;
    margin-bottom: 6px;
    border-radius: 9999px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    background: rgba(239, 68, 68, 0.1);
    color: #FC8181;
    border: 1px solid rgba(239, 68, 68, 0.25);
}
.sqlgpt-badge-blue {
    background: rgba(99, 179, 237, 0.1);
    color: #90CDF4;
    border: 1px solid rgba(99, 179, 237, 0.25);
}
.sqlgpt-badge-green {
    background: rgba(72, 187, 120, 0.1);
    color: #68D391;
    border: 1px solid rgba(72, 187, 120, 0.25);
}
.sqlgpt-badge-purple {
    background: rgba(159, 122, 234, 0.1);
    color: #B794F4;
    border: 1px solid rgba(159, 122, 234, 0.25);
}

/* ── Chat messages ──────────────────────────────────────────────────── */
.stChatMessage {
    background: rgba(13, 27, 42, 0.6) !important;
    border: 1px solid rgba(255, 255, 255, 0.05) !important;
    border-radius: 16px !important;
    padding: 16px 20px !important;
    margin-bottom: 12px !important;
    backdrop-filter: blur(12px);
}
.stChatMessage[data-testid="stChatMessage-user"] {
    border-color: rgba(99, 179, 237, 0.15) !important;
    background: rgba(99, 179, 237, 0.04) !important;
}
.stChatMessage[data-testid="stChatMessage-assistant"] {
    border-color: rgba(159, 122, 234, 0.12) !important;
    background: rgba(159, 122, 234, 0.03) !important;
}

/* ── Chat input ─────────────────────────────────────────────────────── */
.stChatInput textarea {
    background: rgba(13, 27, 42, 0.9) !important;
    border: 1px solid rgba(99, 179, 237, 0.2) !important;
    border-radius: 14px !important;
    color: #E2E8F0 !important;
    font-size: 0.95rem !important;
    padding: 14px 16px !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.stChatInput textarea:focus {
    border-color: rgba(99, 179, 237, 0.5) !important;
    box-shadow: 0 0 0 3px rgba(99, 179, 237, 0.08) !important;
}

/* ── Primary buttons ────────────────────────────────────────────────── */
.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    font-size: 0.82rem;
    letter-spacing: 0.02em;
    transition: all 0.2s ease;
    border: 1px solid rgba(99, 179, 237, 0.2);
    background: rgba(99, 179, 237, 0.07);
    color: #90CDF4;
}
.stButton > button:hover {
    background: rgba(99, 179, 237, 0.15);
    border-color: rgba(99, 179, 237, 0.4);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(99, 179, 237, 0.15);
}

/* ── Prompt chip buttons ─────────────────────────────────────────────── */
.prompt-chip button {
    background: rgba(13, 27, 42, 0.7) !important;
    border: 1px solid rgba(99, 179, 237, 0.15) !important;
    color: #94A3B8 !important;
    font-size: 0.78rem !important;
    border-radius: 10px !important;
    padding: 8px 12px !important;
    text-align: left !important;
    white-space: normal !important;
    height: auto !important;
    min-height: 48px !important;
    line-height: 1.4 !important;
}
.prompt-chip button:hover {
    border-color: rgba(99, 179, 237, 0.4) !important;
    color: #E2E8F0 !important;
    background: rgba(99, 179, 237, 0.08) !important;
}

/* ── DataFrames / Tables ────────────────────────────────────────────── */
.stDataFrame {
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.06);
}
.stDataFrame thead tr th {
    background: rgba(15, 23, 42, 0.9) !important;
    color: #94A3B8 !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.07) !important;
}
.stDataFrame tbody tr:hover td {
    background: rgba(99, 179, 237, 0.04) !important;
}

/* ── Expanders ──────────────────────────────────────────────────────── */
.stExpander {
    border: 1px solid rgba(255, 255, 255, 0.05) !important;
    border-radius: 12px !important;
    background: rgba(13, 27, 42, 0.5) !important;
    overflow: hidden;
}
.stExpander summary {
    color: #94A3B8 !important;
    font-weight: 500;
    font-size: 0.85rem;
}
.stExpander summary:hover {
    color: #CBD5E1 !important;
}

/* ── Metrics ────────────────────────────────────────────────────────── */
[data-testid="stMetric"] {
    background: rgba(13, 27, 42, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 14px 18px;
    text-align: center;
}
[data-testid="stMetricLabel"] {
    color: #64748B !important;
    font-size: 0.72rem !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
[data-testid="stMetricValue"] {
    color: #E2E8F0 !important;
    font-weight: 700 !important;
    font-size: 1.5rem !important;
}

/* ── Info / success / error boxes ──────────────────────────────────── */
.stAlert {
    border-radius: 12px !important;
    border-left-width: 3px !important;
}

/* ── Code blocks ────────────────────────────────────────────────────── */
.stCodeBlock pre, pre code {
    font-family: 'JetBrains Mono', 'Fira Code', monospace !important;
    font-size: 0.82rem !important;
    background: rgba(6, 11, 20, 0.95) !important;
    border: 1px solid rgba(99, 179, 237, 0.1) !important;
    border-radius: 10px !important;
}

/* ── Download buttons ───────────────────────────────────────────────── */
.stDownloadButton > button {
    background: rgba(72, 187, 120, 0.08) !important;
    border: 1px solid rgba(72, 187, 120, 0.2) !important;
    color: #68D391 !important;
    border-radius: 10px !important;
    font-size: 0.8rem !important;
    font-weight: 600 !important;
}
.stDownloadButton > button:hover {
    background: rgba(72, 187, 120, 0.15) !important;
    border-color: rgba(72, 187, 120, 0.4) !important;
    transform: translateY(-1px);
}

/* ── Radio buttons ──────────────────────────────────────────────────── */
.stRadio > div {
    gap: 8px;
}
.stRadio > div > label {
    background: rgba(13, 27, 42, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 8px;
    padding: 8px 14px;
    cursor: pointer;
    transition: all 0.15s ease;
    color: #94A3B8;
    font-size: 0.83rem;
}
.stRadio > div > label:hover {
    border-color: rgba(99, 179, 237, 0.3);
    color: #E2E8F0;
}

/* ── Spinner ────────────────────────────────────────────────────────── */
.stSpinner > div {
    border-top-color: #63B3ED !important;
}

/* ── Scrollbar ──────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(99, 179, 237, 0.2); border-radius: 99px; }
::-webkit-scrollbar-thumb:hover { background: rgba(99, 179, 237, 0.4); }

/* ── Connection status banner ───────────────────────────────────────── */
.conn-banner {
    background: rgba(72, 187, 120, 0.06);
    border: 1px solid rgba(72, 187, 120, 0.2);
    border-radius: 12px;
    padding: 10px 18px;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 0.85rem;
    color: #A0AEC0;
}
.conn-banner strong { color: #68D391; }

/* ── Status dot ─────────────────────────────────────────────────────── */
.status-dot {
    height: 8px; width: 8px;
    background: #48BB78;
    border-radius: 50%;
    display: inline-block;
    margin-right: 6px;
    box-shadow: 0 0 6px rgba(72,187,120,0.5);
    animation: pulse-dot 2s infinite;
}
@keyframes pulse-dot {
    0%, 100% { box-shadow: 0 0 6px rgba(72,187,120,0.5); }
    50%       { box-shadow: 0 0 12px rgba(72,187,120,0.9); }
}

/* ── Result answer card ─────────────────────────────────────────────── */
.answer-card {
    background: linear-gradient(135deg, rgba(99,179,237,0.05), rgba(159,122,234,0.05));
    border: 1px solid rgba(99,179,237,0.12);
    border-radius: 14px;
    padding: 18px 22px;
    margin-bottom: 16px;
    line-height: 1.7;
    font-size: 0.93rem;
    color: #CBD5E1;
}

/* ── Section divider ────────────────────────────────────────────────── */
hr {
    border: none;
    border-top: 1px solid rgba(255,255,255,0.05);
    margin: 20px 0;
}

/* ── Hide Streamlit default footer / hamburger ──────────────────────── */
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent !important; }
</style>
"""
