"""Presentation for the SQL-GPT data workspace. No SQL or database logic here."""

from html import escape
import re
from typing import Any, Dict, Optional

import pandas as pd
import streamlit as st
from src.llm.models import GROQ_MODELS, DEFAULT_MODEL_ID, FALLBACK_ORDER
from src.llm.sql_chain import SQLGenerationEngine
from src.llm.viz_engine import VisualizationEngine
from src.ui.execution_tracker import render_saved_execution

_LOGO = ('<span class="sg-logo"><svg viewBox="0 0 24 24" fill="none" '
         'stroke="currentColor" stroke-width="1.6" aria-hidden="true">'
         '<ellipse cx="12" cy="5" rx="8" ry="3"/>'
         '<path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>'
         '</svg></span>')


def render_brand() -> None:
    st.sidebar.markdown(f'<div class="sg-brand">{_LOGO}<span>SQL-GPT</span></div>', unsafe_allow_html=True)


def render_header() -> str:
    """Compact workspace header with the actual primary-model widget."""
    left, right = st.columns([1.5, 1], vertical_alignment="center")
    left.markdown('<div class="sg-breadcrumb">Workspace / <strong>AI Assistant</strong></div>', unsafe_allow_html=True)
    choices = list(GROQ_MODELS)
    return right.selectbox(
        "AI model", choices, index=choices.index(DEFAULT_MODEL_ID),
        format_func=lambda mid: GROQ_MODELS[mid]["name"],
        key="workspace_model", label_visibility="collapsed",
    )


def render_sidebar_config(current_model_id: Optional[str] = None):
    """Settings are collapsed and the primary-model selector lives in the header."""
    model = current_model_id or DEFAULT_MODEL_ID
    with st.sidebar.expander("Settings", expanded=not bool(st.session_state.get("groq_api_key"))):
        api_key = st.text_input(
            "Groq API Key", type="password", key="workspace_api_key",
            value=st.session_state.get("groq_api_key", ""),
            placeholder="Enter your API key",
            help="Your key is used for the existing Groq model requests.",
        )
        st.session_state.groq_api_key = api_key
        if not api_key:
            st.markdown("[Get a Groq API key](https://console.groq.com/keys)")
        st.caption(f"Primary model: {GROQ_MODELS[model]['name']}")
        st.caption(f"Context: {GROQ_MODELS[model]['context_length']:,} tokens (configured)")
        st.markdown("**Fallback chain**")
        for mid in [DEFAULT_MODEL_ID] + FALLBACK_ORDER:
            if mid != model:
                st.caption(GROQ_MODELS[mid]["name"])
    return api_key, model


def render_appearance():
    """Use the real native theme control, not a CSS-only imitation."""
    st.sidebar.markdown('<div class="sg-section">Appearance</div>', unsafe_allow_html=True)
    st.sidebar.caption("Light / Dark / System — open ⋮ at the top-right of the app to change theme. All native widgets follow that selection.")


def render_connection(name, schema_info, connected, target=st):
    label = escape(str(name)) if name and connected else "No database connected"
    detail = f"{len(schema_info)} tables connected" if connected else "Choose a source to begin"
    dot = "sg-dot" if connected else "sg-dot off"
    target.markdown(f'<div class="sg-connection"><span class="{dot}"></span><strong>{label}</strong><span class="sg-subtle">· {detail}</span></div>', unsafe_allow_html=True)


def render_schema_explorer(schema_info: Dict[str, Any]) -> None:

    with st.sidebar.expander("Schema Explorer", expanded=False):

        if not schema_info:
            st.caption("Connect a database to browse its tables.")
            return

        st.caption(f"{len(schema_info)} tables")

        search = st.text_input(
            "Search schema",
            placeholder="Filter tables or columns…",
            key="schema_search",
            label_visibility="collapsed"
        ).casefold()

        matched = 0

        for table, info in schema_info.items():

            cols = info.get("columns", [])

            if (
                search
                and search not in table.casefold()
                and not any(
                    search in str(c[0]).casefold()
                    for c in cols
                )
            ):
                continue

            matched += 1

            with st.expander(f"{table} · {len(cols)} columns"):

                for name, kind in cols:
                    st.markdown(
                        f'<div class="sg-schema-row">'
                        f'<span>{escape(str(name))}</span>'
                        f'<small>{escape(str(kind))}</small>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                for fk in info.get("foreign_keys", []):
                    st.text(
                        f"{', '.join(fk.get('constrained_columns') or [])}"
                        f" → {fk.get('referred_table', '')}"
                    )

        if not matched:
            st.caption("No matching tables or columns.")


def render_example_queries(sample=True) -> None:
    st.markdown('<div class="sg-welcome"><h1>Ask your database.</h1><p>Turn natural language into SQL, data and insights.</p></div>', unsafe_allow_html=True)
    examples = ["Top 5 customers by total spend", "Product inventory by category chart",
                "Average salary by department", "Monthly revenue trend line chart",
                "Products with stock below 50 units", "Order distribution by country (pie)"] if sample else [
                    "What tables are available?", "Show a sample of records from a table", "Count rows in each available table"]
    st.caption("Try a question")
    for start in range(0, len(examples), 2):
        for col, prompt in zip(st.columns(2), examples[start:start+2]):
            if col.button(prompt, key=f"chip_{start}_{prompt}", use_container_width=True):
                st.session_state.submitted_prompt = prompt


def _display_markdown(text):
    # SQL assistant results frequently contain currency, not LaTeX math.
    return re.sub(r"(?<!\\)\$", lambda m: "\\$", str(text))


def render_sql_explanation(entry: Dict[str, Any], api_key: str, model_id: Optional[str]) -> None:
    """The original on-demand Groq explanation, cached on the same result."""
    if not entry.get("sql_explanation"):
        if st.button("Explain SQL", key=f"explain_{entry['id']}"):
            if not api_key:
                st.warning("Add your Groq API key in Settings to explain this query.")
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
                    st.error("Could not explain this query. Try again.")
    if entry.get("sql_explanation"):
        st.markdown("**SQL explanation**")
        st.markdown(_display_markdown(entry["sql_explanation"]))


def _number_config(df):
    # Formatting is presentation-only; downloads keep original precision.
    config = {}
    if not df.columns.is_unique:
        return config
    for col in df.select_dtypes(include=["number"]).columns:
        series = df[col].dropna()
        if pd.api.types.is_integer_dtype(df[col]) or (not series.empty and (series % 1 == 0).all()):
            fmt = "%d"
        else:
            fmt = "%.2f"
        config[col] = st.column_config.NumberColumn(str(col), format=fmt)
    return config


def _render_data(entry, df):
    if df is None:
        st.caption("No result data is available for this request.")
        return
    st.caption(f"{len(df):,} rows · {len(df.columns)} columns · displayed precision may be rounded")
    if df.empty:
        st.info("The query returned no matching records.")
        return
    st.dataframe(df, use_container_width=True, hide_index=True, column_config=_number_config(df))
    left, right, _ = st.columns([1, 1, 3])
    left.download_button("Download CSV", df.to_csv(index=False).encode("utf-8"), "sqlgpt_results.csv", "text/csv", key=f"csv_{entry['id']}", use_container_width=True)
    right.download_button("Download JSON", df.to_json(orient="records", indent=2).encode("utf-8"), "sqlgpt_results.json", "application/json", key=f"json_{entry['id']}", use_container_width=True)


def _chart_defaults(viz_engine, df, question):
    """Preserve the chart engine; don't chart an ID when a useful measure exists."""
    rec = dict(viz_engine.auto_recommend_chart(df, question) or {})
    numeric = df.select_dtypes(include=["number"]).columns.tolist()
    def is_id(name):
        return bool(re.search(r"(^id$|_id$|^id_|(^|_)key$|^index$)", str(name).casefold()))
    measures = [c for c in numeric if not is_id(c)]
    if rec.get("type") in ("bar", "line", "pie") and is_id(rec.get("y")):
        candidates = [c for c in measures if c != rec.get("x")]
        if candidates:
            rec["y"] = candidates[0]
    return rec


def _style_figure(fig):
    # Streamlit's native theme controls colors, including axis text and grid.
    # Remove the chart engine's explicit plotly_dark template and hover colors.
    fig.update_layout(template=None, font=dict(family=None, color=None),
                      hoverlabel=dict(bgcolor=None, font_size=None),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=25, r=25, t=48, b=45), height=390)
    for trace in fig.data:
        if trace.type in ("bar", "scatter", "histogram", "box"):
            trace.marker.color = "#62768C"
            if trace.type == "scatter":
                trace.line.color = "#62768C"
    return fig


def _render_chart(entry, df, viz_engine):
    if df is None or df.empty or len(df.columns) == 0:
        st.caption("No data to visualize.")
        return
    question = entry.get("user_query", "")
    rec = _chart_defaults(viz_engine, df, question)
    if not rec and not viz_engine.is_visualization_requested(question):
        st.caption("No automatic chart is recommended for this result.")
        return
    chart_types = ["bar", "horizontal bar", "line", "pie", "scatter", "histogram", "area", "box"]
    cols = df.columns.tolist()
    numeric = df.select_dtypes(include=["number"]).columns.tolist()
    default_type = rec.get("type", "bar")
    if default_type == "bar" and rec.get("x") not in numeric and rec.get("y") in numeric:
        default_type = "horizontal bar"
    default_type = default_type if default_type in chart_types else "bar"
    with st.expander("Customize chart"):
        a, b, c = st.columns(3)
        kind = a.selectbox("Chart type", chart_types, index=chart_types.index(default_type), key=f"vt_{entry['id']}")
        x = b.selectbox("Category / X axis", cols, index=cols.index(rec.get("x")) if rec.get("x") in cols else 0, key=f"vx_{entry['id']}")
        y_opts = ([None] + numeric) if kind in ("pie", "histogram") else (numeric or cols)
        default_y = rec.get("y") if rec.get("y") in y_opts else y_opts[0]
        y = c.selectbox("Value / Y axis", y_opts, index=y_opts.index(default_y), format_func=lambda v: "None" if v is None else str(v), key=f"vy_{entry['id']}_{kind}")
    title = f"{str(y).replace('_', ' ').title()} by {str(x).replace('_', ' ').title()}" if y is not None else f"Distribution of {str(x).replace('_', ' ')}"
    # The existing engine still constructs all charts. Horizontal bars are a presentation variant.
    if kind == "horizontal bar" and y is None:
        st.caption("Choose a numeric value column for a horizontal bar chart.")
        return
    fig = viz_engine.create_figure(df, "bar" if kind == "horizontal bar" else kind, x, y, title=title)
    if fig is None:
        st.info("This chart is not available for the selected columns. Try a different chart type or axes.")
        return
    if kind == "horizontal bar":
        for trace in fig.data:
            if trace.type == "bar":
                trace.x, trace.y = trace.y, trace.x
                trace.orientation = "h"
                trace.hovertemplate = "%{y}: %{x:,.2f}<extra></extra>"
        fig.update_xaxes(title_text=str(y).replace("_", " "), type="linear")
        fig.update_yaxes(title_text=None, type="category", autorange="reversed")
    st.plotly_chart(_style_figure(fig), use_container_width=True, theme="streamlit", key=f"chart_{entry['id']}")


def render_query_result_card(entry: Dict[str, Any], viz_engine: VisualizationEngine,
                             api_key: str = "", model_id: Optional[str] = None) -> None:
    df = entry.get("dataframe")
    success = df is not None
    retries = entry.get("retries_used", 0)
    state = "Query completed" if success else "Query failed"
    st.caption(f"{state} · {retries} repair attempt{'s' if retries != 1 else ''}" if retries else state)
    # State-aware native tabs keep the selected tab when Explain SQL or chart controls rerun.
    insights, sql, data, chart, execution = st.tabs(["Insights", "SQL", "Data", "Chart", "Execution"],
                                                     key=f"result_tabs_{entry['id']}", on_change="rerun")
    # Render all tabs so widgets retain their state. No model call except an explicit Explain click.
    with insights:
        if entry.get("summary"):
            if success:
                st.markdown(_display_markdown(entry["summary"]))
            else:
                st.error(str(entry["summary"]))
        elif success:
            st.caption(f"Retrieved {len(df):,} rows.")
        else:
            st.caption("No response was generated.")
    with sql:
        if entry.get("sql_query"):
            st.caption("Generated SQL" if success else "Attempted SQL")
            st.code(entry["sql_query"], language="sql")
            render_sql_explanation(entry, api_key, model_id)
        else:
            st.caption("No SQL was generated.")
    with data:
        _render_data(entry, df)
    with chart:
        _render_chart(entry, df, viz_engine)
    with execution:
        if entry.get("execution_stages"):
            render_saved_execution(entry["execution_stages"], success)
        else:
            st.caption("Execution details are unavailable for this result.")
