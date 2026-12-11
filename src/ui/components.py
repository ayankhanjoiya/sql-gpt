"""Streamlit UI Components for SQLGPT — Modern Dark Redesign.

Provides reusable presentation components for headers, model & database controls,
schema browser, chat bubbles, SQL preview, and interactive Plotly chart views.
"""

import streamlit as st
import pandas as pd
from typing import Dict, Any, Optional
from src.llm.models import GROQ_MODELS, DEFAULT_MODEL_ID
from src.llm.sql_chain import SQLGenerationEngine
from src.llm.viz_engine import VisualizationEngine


# ── Header ───────────────────────────────────────────────────────────────────

def render_header() -> None:
    """Render the SQLGPT hero header with gradient title and feature badges."""
    st.markdown("""
        <div style="padding: 8px 0 4px 0;">
            <div style="display:flex; align-items:center; gap:14px; margin-bottom:10px;">
                <div style="
                    width:44px; height:44px; border-radius:12px;
                    background:linear-gradient(135deg,#4299E1,#9F7AEA);
                    display:flex; align-items:center; justify-content:center;
                    font-size:1.4rem; box-shadow:0 4px 20px rgba(66,153,225,0.3);">
                    🤖
                </div>
                <div>
                    <h1 style="
                        margin:0; line-height:1;
                        font-size:2rem; font-weight:800;
                        background:linear-gradient(135deg,#63B3ED 0%,#9F7AEA 60%,#FC8181 100%);
                        -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
                        SQL GPT
                    </h1>
                    <p style="margin:2px 0 0 1px; font-size:0.82rem; color:#64748B; letter-spacing:0.04em;">
                        NATURAL LANGUAGE → SQL → INSIGHTS
                    </p>
                </div>
            </div>
            <div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:4px;">
                <span class="sqlgpt-badge">⚡ Groq Inference</span>
                <span class="sqlgpt-badge-purple">🧠 Llama 3.1 8B</span>
                <span class="sqlgpt-badge-blue">🔗 LangChain LCEL</span>
                <span class="sqlgpt-badge-green">🔒 Read-Only Safe</span>
                <span class="sqlgpt-badge-blue">📊 Auto Visualizations</span>
                <span class="sqlgpt-badge">🔄 Self-Healing SQL</span>
            </div>
        </div>
        <hr style="border:none; border-top:1px solid rgba(255,255,255,0.05); margin:16px 0 8px 0;">
    """, unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────

def render_sidebar_config(current_model_id: Optional[str] = None):
    """Render sidebar: API key input and primary model selector."""
    st.sidebar.markdown("""
        <div style="
            background:linear-gradient(135deg,rgba(66,153,225,0.08),rgba(159,122,234,0.08));
            border:1px solid rgba(99,179,237,0.12);
            border-radius:12px; padding:14px 16px; margin-bottom:16px;">
            <div style="font-size:1rem; font-weight:700; color:#E2E8F0; margin-bottom:4px;">
                🤖 SQL GPT
            </div>
            <div style="font-size:0.72rem; color:#64748B; letter-spacing:0.04em;">
                Natural Language → SQL · Powered by Groq
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.sidebar.markdown("#### 🔑 API Configuration")
    api_key = st.sidebar.text_input(
        "Groq API Key",
        type="password",
        value=st.session_state.get("groq_api_key", ""),
        placeholder="gsk_••••••••••••••••",
        help="Free key at console.groq.com — no credit card needed"
    )
    if api_key:
        st.session_state["groq_api_key"] = api_key
    if not api_key:
        st.sidebar.markdown(
            "<div style='font-size:0.75rem; color:#F6AD55; margin-top:-8px;'>"
            "⚠️ <a href='https://console.groq.com' target='_blank' "
            "style='color:#F6AD55;'>Get a free key →</a></div>",
            unsafe_allow_html=True
        )

    st.sidebar.markdown("---")
    st.sidebar.markdown("#### 🤖 Model")
    model_choices = list(GROQ_MODELS.keys())
    model_labels = {
        k: f"{v['name']} {'★' if v['is_default'] else ''}"
        for k, v in GROQ_MODELS.items()
    }
    selected_model_id = st.sidebar.selectbox(
        "Primary LLM",
        model_choices,
        format_func=lambda x: model_labels.get(x, x),
        index=0,
        label_visibility="collapsed"
    )
    model_meta = GROQ_MODELS[selected_model_id]
    st.sidebar.caption(f"📐 {model_meta['context_length']:,} ctx · {model_meta['description'][:60]}…")

    with st.sidebar.expander("🛡️ Fallback Chain", expanded=False):
        st.markdown("""
**Auto-fallback order:**
1. `Llama 3.1 8B` — ultra-fast SQL
2. `GPT-OSS 20B` — fast MoE backup
3. `GPT-OSS 120B` — deep reasoning
4. `Qwen 3.8 27B` — final safety net
        """)

    return api_key, selected_model_id


def render_schema_explorer(schema_info: Dict[str, Any]) -> None:
    """Render collapsible schema explorer in sidebar."""
    st.sidebar.markdown("---")
    if not schema_info:
        st.sidebar.markdown(
            "<div style='text-align:center; color:#475569; font-size:0.8rem; padding:12px;'>"
            "🗄️ Connect a database to explore its schema"
            "</div>",
            unsafe_allow_html=True
        )
        return

    st.sidebar.markdown(f"#### 🗄️ Schema — {len(schema_info)} tables")
    search_query = st.sidebar.text_input(
        "Search", "", placeholder="Filter tables or columns…", label_visibility="collapsed"
    ).lower()

    for table_name, info in schema_info.items():
        columns = info.get("columns", [])
        col_names = [c[0] for c in columns]
        if search_query and search_query not in table_name.lower() and not any(
            search_query in c.lower() for c in col_names
        ):
            continue
        with st.sidebar.expander(f"📋 {table_name}  ·  {len(columns)} cols"):
            for col_name, col_type in columns:
                highlight = "color:#63B3ED;" if search_query and search_query in col_name.lower() else "color:#94A3B8;"
                st.markdown(
                    f"<div style='font-size:0.8rem; padding:2px 0;'>"
                    f"<code style='{highlight} background:transparent;'>{col_name}</code>"
                    f"<span style='color:#475569; font-size:0.72rem;'> · {col_type}</span></div>",
                    unsafe_allow_html=True
                )
            fks = info.get("foreign_keys", [])
            if fks:
                st.markdown("<div style='margin-top:8px; font-size:0.75rem; color:#64748B;'>🔗 Relations</div>", unsafe_allow_html=True)
                for fk in fks:
                    st.markdown(
                        f"<div style='font-size:0.75rem; color:#94A3B8; padding:1px 0;'>"
                        f"`{fk.get('constrained_columns')}` → `{fk.get('referred_table')}`</div>",
                        unsafe_allow_html=True
                    )


# ── Example query chips ───────────────────────────────────────────────────────

def render_example_queries() -> None:
    """Render suggestion chips — clicking submits the prompt."""
    example_prompts = [
        ("🏆", "Top 5 customers by total spend"),
        ("📦", "Product inventory by category chart"),
        ("💰", "Average salary by department"),
        ("📈", "Monthly revenue trend line chart"),
        ("⚠️", "Products with stock below 50 units"),
        ("🌍", "Order distribution by country (pie)"),
    ]
    st.markdown(
        "<p style='font-size:0.78rem; color:#64748B; margin-bottom:8px; "
        "letter-spacing:0.05em; text-transform:uppercase;'>✦ Try these</p>",
        unsafe_allow_html=True
    )
    cols = st.columns(3)
    for idx, (icon, prompt) in enumerate(example_prompts):
        with cols[idx % 3]:
            st.markdown('<div class="prompt-chip">', unsafe_allow_html=True)
            if st.button(f"{icon}  {prompt}", key=f"chip_{idx}", use_container_width=True):
                st.session_state["submitted_prompt"] = prompt
            st.markdown('</div>', unsafe_allow_html=True)


# ── Result card ───────────────────────────────────────────────────────────────

def render_sql_explanation(entry: Dict[str, Any], api_key: str, model_id: Optional[str]) -> None:
    """Explain one historical query on demand and retain the text on its entry."""
    if st.button("Explain SQL", key=f"explain_{entry['id']}") and not entry.get("sql_explanation"):
        if not api_key:
            st.warning("Provide your Groq API key to explain this query.")
        else:
            try:
                with st.spinner("Explaining SQL…"):
                    engine = SQLGenerationEngine(api_key=api_key, preferred_model=model_id)
                    explanation = engine.explain_sql(entry["sql_query"], entry.get("dialect", "SQL"))
                if explanation:
                    entry["sql_explanation"] = explanation
                else:
                    st.warning("No explanation was returned. Try again.")
            except Exception:
                st.error("Could not explain this SQL query. Try again.")

    if entry.get("sql_explanation"):
        with st.expander("SQL explanation", expanded=True):
            st.markdown(entry["sql_explanation"])


def render_query_result_card(
    entry: Dict[str, Any], viz_engine: VisualizationEngine,
    api_key: str = "", model_id: Optional[str] = None,
) -> None:
    """Render the full result card: summary → SQL → table → chart."""

    retries = entry.get("retries_used", 0)
    retry_badge = ""
    if retries:
        retry_badge = (
            f" <span style='font-size:0.72rem; background:rgba(246,173,85,0.1); "
            f"color:#F6AD55; border:1px solid rgba(246,173,85,0.25); "
            f"border-radius:99px; padding:2px 8px;'>🔄 {retries} self-heal retry</span>"
        )

    # ── Answer / Summary
    summary = entry.get("summary")
    if summary:
        st.markdown(
            f"<div class='answer-card'>💡 <strong>Answer</strong>{retry_badge}<br><br>{summary}</div>",
            unsafe_allow_html=True
        )

    # ── SQL block
    sql_query = entry.get("sql_query")
    if sql_query:
        with st.expander("💻 Generated SQL", expanded=False):
            st.code(sql_query, language="sql")
        render_sql_explanation(entry, api_key, model_id)

    # ── Data table
    df = entry.get("dataframe")
    if df is not None and not df.empty:
        m1, m2, m3 = st.columns([1, 1, 4])
        m1.metric("Rows", f"{len(df):,}")
        m2.metric("Columns", len(df.columns))

        st.dataframe(df, use_container_width=True, hide_index=True)

        # Exports
        dl1, dl2, _ = st.columns([1, 1, 3])
        dl1.download_button(
            "⬇️ CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="sqlgpt_results.csv",
            mime="text/csv",
            key=f"csv_{entry['id']}",
            use_container_width=True,
        )
        dl2.download_button(
            "⬇️ JSON",
            data=df.to_json(orient="records", indent=2).encode("utf-8"),
            file_name="sqlgpt_results.json",
            mime="application/json",
            key=f"json_{entry['id']}",
            use_container_width=True,
        )

        # ── Visualization
        query_text = entry.get("user_query", "")
        viz_requested = viz_engine.is_visualization_requested(query_text)
        chart_rec = viz_engine.auto_recommend_chart(df, query_text)

        if viz_requested or chart_rec:
            st.markdown(
                "<div style='margin-top:20px; font-size:0.78rem; color:#64748B; "
                "letter-spacing:0.05em; text-transform:uppercase; margin-bottom:4px;'>"
                "📊 Visualization</div>",
                unsafe_allow_html=True
            )

            chart_types = ["bar", "line", "pie", "scatter", "histogram", "area", "box"]
            default_type_idx = (
                chart_types.index(chart_rec["type"])
                if chart_rec and chart_rec["type"] in chart_types
                else 0
            )
            all_cols = df.columns.tolist()
            num_cols = df.select_dtypes(include=["number"]).columns.tolist()

            with st.expander("⚙️ Customize chart", expanded=False):
                vc1, vc2, vc3 = st.columns(3)
                chosen_chart = vc1.selectbox(
                    "Type", chart_types, index=default_type_idx,
                    key=f"vt_{entry.get('id')}"
                )
                default_x = chart_rec.get("x") if chart_rec else all_cols[0]
                default_x_idx = all_cols.index(default_x) if default_x in all_cols else 0
                chosen_x = vc2.selectbox(
                    "X axis", all_cols, index=default_x_idx,
                    key=f"vx_{entry.get('id')}"
                )
                num_options = (
                    ["None"] + num_cols
                    if chosen_chart in ["histogram", "pie"]
                    else (num_cols if num_cols else all_cols)
                )
                default_y = chart_rec.get("y") if chart_rec else (num_options[0] if num_options else None)
                default_y_idx = num_options.index(default_y) if default_y in num_options else 0
                chosen_y_raw = vc3.selectbox(
                    "Y axis", num_options, index=default_y_idx,
                    key=f"vy_{entry.get('id')}"
                )
                chosen_y = None if chosen_y_raw == "None" else chosen_y_raw

            fig = viz_engine.create_figure(
                df, chosen_chart, chosen_x, chosen_y,
                title=f"{query_text[:55]}…" if len(query_text) > 55 else query_text,
            )
            if fig:
                st.plotly_chart(fig, use_container_width=True, key=f"chart_{entry['id']}")
