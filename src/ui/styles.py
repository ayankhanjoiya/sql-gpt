"""Small, theme-neutral presentation rules. Native Streamlit controls own their colors."""

CUSTOM_CSS = """<style>
/* Do not override widget, code-editor, dataframe or chart colors. */
[data-testid="stMainBlockContainer"] {
    max-width: 1120px;
    padding-top: 3.1rem;
    padding-bottom: 2.25rem;
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {padding-top: .5rem;}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap: .7rem;}
[data-testid="stSidebar"] [data-testid="stExpander"] {border-radius: 7px;}
[data-testid="stChatMessage"] {padding: .8rem 0; border-radius: 0; background: transparent;}
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p {line-height: 1.65;}
[data-testid="stChatMessage"] [data-testid="stChatMessageContent"] {min-width: 0;}
[data-testid="stTabs"] [role="tablist"] {gap: .65rem;}
[data-testid="stTabs"] [role="tab"] {font-size: .88rem; padding: .65rem .35rem;}
[data-testid="stButton"] button, [data-testid="stDownloadButton"] button {
    border-radius: 7px; transition: border-color .15s ease, box-shadow .15s ease;
}
[data-testid="stChatInput"] {border-radius: 12px;}
.sg-brand {display:flex;align-items:center;gap:10px; font-size:1.12rem;font-weight:650;letter-spacing:-.025em; margin:.3rem 0 .8rem;}
.sg-logo {display:inline-flex;align-items:center;justify-content:center; width:32px;height:32px;border:1px solid currentColor;border-radius:8px;flex:none;}
.sg-logo svg {width:20px;height:20px;}
.sg-breadcrumb {font-size:.87rem; opacity:.78; padding:.65rem 0;}
.sg-connection {display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:.82rem; margin:.15rem 0 .75rem;}
.sg-dot {width:7px;height:7px;background:#22a06b;border-radius:50%;flex:none;}
.sg-dot.off {background:#a2a6ad;}
.sg-subtle {opacity:.72;}
.sg-welcome {text-align:center; padding:2.2rem 0 1.3rem;}
.sg-welcome h1 {font-size:2.2rem;font-weight:650; letter-spacing:-.055em; line-height:1.16;margin:.4rem 0;}
.sg-welcome p {font-size:1rem;opacity:.75; margin:.7rem 0 0;}
.sg-section {font-size:.72rem;font-weight:650;letter-spacing:.09em;text-transform:uppercase;opacity:.72;margin:.6rem 0 .15rem;}
.sg-schema-row {display:flex;justify-content:space-between;align-items:baseline;gap:.5rem;font-size:.78rem; padding:2px 0;overflow-wrap:anywhere;}
.sg-schema-row small {opacity:.68;text-align:right;}
@media(max-width:760px) {
    [data-testid="stMainBlockContainer"] {padding:2.7rem 1rem 1.75rem;}
    .sg-welcome {padding:1.1rem 0 .7rem;}
    .sg-welcome h1 {font-size:1.7rem;}
    [data-testid="stTabs"] [role="tablist"] {gap:.25rem;}
}
@media(prefers-reduced-motion:reduce) {
    [data-testid="stButton"] button, [data-testid="stDownloadButton"] button {transition:none;}
}
</style>"""
