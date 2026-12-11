"""SQLGPT — Natural Language SQL Assistant.

Main application entry point orchestrating Streamlit UI, LangChain LCEL SQL Engine,
Groq multi-model fallback, read-only security validation, and Plotly visualizations.
"""

from hashlib import sha256
import os
import uuid
from pathlib import Path
from tempfile import TemporaryDirectory
from sqlalchemy.pool import NullPool
import streamlit as st
from dotenv import load_dotenv

from src.db.sqlite import SQLiteConnector
from src.db.spreadsheet import SpreadsheetConnector
from src.db.postgres import PostgreSQLConnector
from src.db.mysql import MySQLConnector
from src.llm.sql_chain import SQLGenerationEngine
from src.llm.viz_engine import VisualizationEngine
from src.ui.styles import CUSTOM_CSS
from src.ui.execution_tracker import ExecutionTracker
from src.ui.components import (
    render_header,
    render_brand,
    render_connection,
    render_appearance,
    render_sidebar_config,
    render_schema_explorer,
    render_example_queries,
    render_query_result_card,
)

SPREADSHEET_SOURCE = "Upload CSV / Excel"

# Load environment variables (local dev)
load_dotenv()


def _get_groq_key_from_secrets() -> str:
    """Read GROQ_API_KEY from Streamlit secrets or environment."""
    try:
        return st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        return os.getenv("GROQ_API_KEY", "")


def init_session():
    """Initialize application session states."""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "connector" not in st.session_state:
        st.session_state.connector = SQLiteConnector()
    if "viz_engine" not in st.session_state:
        st.session_state.viz_engine = VisualizationEngine()
    if "groq_api_key" not in st.session_state:
        st.session_state.groq_api_key = _get_groq_key_from_secrets()
    if "db_connected" not in st.session_state:
        st.session_state.db_connected = False
    if "db_name" not in st.session_state:
        st.session_state.db_name = None


def render_spreadsheet_source(connector: SpreadsheetConnector, panel=None):
    """Import a new upload once and disconnect when the file is cleared."""
    panel = panel if panel is not None else st.sidebar
    upload = panel.file_uploader(SPREADSHEET_SOURCE, type=["csv", "xlsx"])
    if upload is None:
        connector.disconnect()
        st.session_state.pop("spreadsheet_import", None)
        st.session_state.db_connected = False
        st.session_state.db_name = None
        return

    identity = (upload.name, sha256(upload.getbuffer()).digest())
    previous_import = st.session_state.get("spreadsheet_import")
    if previous_import is None or identity != previous_import[0]:
        success, message = connector.import_file(upload.name, upload.getvalue())
        st.session_state.spreadsheet_import = (identity, success, message)
    else:
        _, success, message = previous_import

    st.session_state.db_connected = success
    st.session_state.db_name = upload.name if success else None
    if success:
        panel.success(f"✅ Loaded: {upload.name}")
    else:
        panel.error(message)


def clear_sqlite_upload():
    """Remove an old upload after its connector has been disconnected."""
    directory = st.session_state.pop("workspace_sqlite_directory", None)
    st.session_state.pop("workspace_sqlite_upload", None)
    if directory is not None:
        directory.cleanup()


def ensure_sample_database():
    """Ensure the sample database exists, generating it if necessary."""
    sample_db = "extended_sample_data.db"
    if not os.path.exists(sample_db):
        try:
            from create_sample_db import create_extended_sample_database
            create_extended_sample_database()
        except Exception:
            pass
    return sample_db


def main():
    """Main execution loop for SQLGPT."""
    st.set_page_config(
        page_title="SQLGPT — Natural Language SQL Assistant",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Inject custom CSS styles
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    init_session()

    # The header holds the real model selector; no duplicate model control.
    selected_model_id = render_header()
    render_brand()
    connection_slot = st.sidebar.empty()
    db_panel = st.sidebar.expander("Change database", expanded=False,
                                   key="workspace_database_open", on_change="rerun")
    db_source = db_panel.radio(
        "Database source",
        ["Sample SQLite (Enterprise)", "Upload Custom SQLite (.db)", "PostgreSQL / MySQL", SPREADSHEET_SOURCE],
        key="workspace_db_source",
    )

    # Switching the source must never leave a stale connector active.
    connector = st.session_state.connector
    previous_source = st.session_state.get("workspace_previous_source")
    if previous_source != db_source:
        connector.disconnect()
        connector = SpreadsheetConnector() if db_source == SPREADSHEET_SOURCE else SQLiteConnector()
        st.session_state.connector = connector
        st.session_state.db_connected = False
        st.session_state.db_name = None
        st.session_state.pop("spreadsheet_import", None)
        clear_sqlite_upload()
        st.session_state.workspace_previous_source = db_source

    if db_source == SPREADSHEET_SOURCE:
        render_spreadsheet_source(connector, db_panel)
    elif db_source == "Sample SQLite (Enterprise)":
        sample_path = ensure_sample_database()
        reconnect = db_panel.button("Reconnect sample database", use_container_width=True)
        if reconnect or not st.session_state.db_connected:
            success, msg = connector.connect(sample_path)
            st.session_state.db_connected = success
            st.session_state.db_name = "Enterprise Sample DB" if success else None
            if not success:
                db_panel.error(msg)
    elif db_source == "Upload Custom SQLite (.db)":
        uploaded_file = db_panel.file_uploader("Upload SQLite file", type=["db", "sqlite", "sqlite3"],
                                             help="Upload your own SQLite database.")
        if uploaded_file is not None:
            identity = (uploaded_file.name, sha256(uploaded_file.getbuffer()).digest())
            if identity != st.session_state.get("workspace_sqlite_upload"):
                # A rerun must not reconnect to a shared upload file from another session.
                connector.disconnect()
                clear_sqlite_upload()
                directory = None
                try:
                    directory = TemporaryDirectory(prefix="sqlgpt-sqlite-")
                    save_path = Path(directory.name) / "uploaded_custom.db"
                    save_path.write_bytes(uploaded_file.getvalue())
                    success, msg = connector.connect(str(save_path), poolclass=NullPool)
                except OSError:
                    success, msg = False, "Could not save the uploaded SQLite file."
                st.session_state.db_connected = success
                st.session_state.db_name = uploaded_file.name if success else None
                if success:
                    st.session_state.workspace_sqlite_upload = identity
                    st.session_state.workspace_sqlite_directory = directory
                else:
                    connector.disconnect()
                    if directory is not None:
                        directory.cleanup()
                    db_panel.error(msg)
        elif st.session_state.get("workspace_sqlite_upload") is not None:
            connector.disconnect()
            clear_sqlite_upload()
            st.session_state.db_connected = False
            st.session_state.db_name = None
    elif db_source == "PostgreSQL / MySQL":
        engine_type = db_panel.selectbox("Dialect", ["PostgreSQL", "MySQL"])
        host = db_panel.text_input("Host", "localhost")
        port = db_panel.number_input("Port", min_value=1, max_value=65535,
                                     value=5432 if engine_type == "PostgreSQL" else 3306,
                                     key=f"workspace_port_{engine_type}")
        db = db_panel.text_input("Database name", "")
        user = db_panel.text_input("Username", "")
        pwd = db_panel.text_input("Password", type="password")
        if db_panel.button("Connect to server", use_container_width=True):
            connector.disconnect()
            connector = PostgreSQLConnector() if engine_type == "PostgreSQL" else MySQLConnector()
            st.session_state.connector = connector
            success, msg = connector.connect(host=host, port=port, database=db, username=user, password=pwd)
            st.session_state.db_connected = success
            st.session_state.db_name = f"{engine_type}: {db}@{host}" if success else None
            if not success:
                db_panel.error(f"Connection failed: {msg}")

    connected = st.session_state.db_connected
    render_connection(st.session_state.db_name, connector.schema_info, connected, target=connection_slot)
    render_schema_explorer(connector.schema_info)
    api_key, _ = render_sidebar_config(selected_model_id)
    render_appearance()
    render_connection(st.session_state.db_name, connector.schema_info, connected)
    if not st.session_state.chat_history:
        render_example_queries(sample=connected and db_source == "Sample SQLite (Enterprise)")

    # Chat history display & actions
    if st.session_state.chat_history:
        _, col_clear = st.columns([3, 1])
        if col_clear.button("Clear conversation"):
            st.session_state.chat_history = []
            st.rerun()

        for message in st.session_state.chat_history:
            if message["role"] == "user":
                with st.chat_message("user"):
                    st.markdown(message["content"].replace("$", "\\$"))
            elif message["role"] == "assistant":
                with st.chat_message("assistant"):
                    render_query_result_card(message, st.session_state.viz_engine, api_key, selected_model_id)

    # Handle Input from Chat Input or Prompt Chips
    def open_database_panel():
        st.session_state.workspace_database_open = True

    user_prompt = st.chat_input("Ask anything about your database…")

    if "submitted_prompt" in st.session_state and st.session_state["submitted_prompt"]:
        user_prompt = st.session_state["submitted_prompt"]
        st.session_state["submitted_prompt"] = None

    if user_prompt:
        if not api_key:
            st.error("🔑 Please provide your Groq API Key in the sidebar to generate queries.")
            return

        if not st.session_state.db_connected or not connector.schema_info:
            st.error("🗄️ Please connect to a database first.")
            return

        # Append user message
        st.session_state.chat_history.append({"role": "user", "content": user_prompt})

        with st.chat_message("user"):
            st.markdown(user_prompt.replace("$", "\\$"))

        # Execute AI SQL Generation and Self-Healing Pipeline
        with st.chat_message("assistant"):
            tracker = ExecutionTracker()
            try:
                sql_engine = SQLGenerationEngine(api_key=api_key, preferred_model=selected_model_id)
                result = sql_engine.execute_and_self_heal(user_prompt, connector, on_stage=tracker.update_stage)
            except Exception:
                tracker.finish(False)
                raise
            tracker.finish(result["success"])

            if result["success"]:
                result_payload = {
                    "id": str(uuid.uuid4())[:8],
                    "role": "assistant",
                    "user_query": user_prompt,
                    "dialect": connector.dialect_name,
                    "execution_stages": tracker.stages,
                    "sql_query": result["sql_query"],
                    "dataframe": result["dataframe"],
                    "summary": result["summary"],
                    "retries_used": result["retries_used"]
                }
                st.session_state.chat_history.append(result_payload)
                render_query_result_card(result_payload, st.session_state.viz_engine, api_key, selected_model_id)
            else:
                err_payload = {
                    "id": str(uuid.uuid4())[:8],
                    "role": "assistant",
                    "user_query": user_prompt,
                    "dialect": connector.dialect_name,
                    "execution_stages": tracker.stages,
                    "sql_query": result.get("sql_query"),
                    "dataframe": None,
                    "summary": f"❌ **Execution Failed:** {result.get('error')}",
                    "retries_used": result.get("retries_used", 0)
                }
                st.session_state.chat_history.append(err_payload)
                render_query_result_card(err_payload, st.session_state.viz_engine, api_key, selected_model_id)

    st.button("+ Attach data / change database", key="attach_data_shortcut", on_click=open_database_panel,
              help="Opens the existing database source controls in the sidebar.")


if __name__ == "__main__":
    main()
