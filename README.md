# 🤖 SQL GPT

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://coolsql-gpt.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-LCEL-1C3C3C?style=flat)](https://langchain.com/)
[![Groq](https://img.shields.io/badge/Groq-Ultra--Fast_Inference-FF6B35?style=flat)](https://groq.com/)

> **Chat with your database in plain English — no SQL knowledge needed.**

SQL GPT converts natural-language questions into read-only SQL using Groq's ultra-fast LLMs, executes the query, and returns an interactive table, Plotly chart, and a concise AI summary — all with self-healing retries when the first attempt fails.

🌐 **Live Demo:** [coolsql-gpt.streamlit.app](https://coolsql-gpt.streamlit.app/)

---

## ✨ Features

| Feature | Detail |
|---------|--------|
| 🧠 **Multi-model AI** | Llama 3.1 8B primary → automatic fallback to GPT-OSS 20B → GPT-OSS 120B → Qwen 3.8 27B |
| 💬 **Natural language** | Ask questions like *"Top 5 customers by revenue this year"* |
| 🔄 **Self-healing SQL** | On error, feeds the error back to the LLM and retries up to 2× |
| 📊 **Auto visualizations** | Bar, line, pie, scatter, histogram, area, box — Plotly interactive |
| 🔒 **Read-only safe** | AST-level SQL validation + DB-level `PRAGMA query_only` / `default_transaction_read_only` |
| 🗄️ **Multi-DB & Custom Data** | Upload custom `.db` SQLite files, connect PostgreSQL/MySQL, or use the sample database |
| ⬇️ **Export** | Download results as CSV or JSON |
| 🗂️ **Schema explorer** | Live sidebar schema browser with column search |

---

## 🚀 Quick Start

### 1. Clone & install

```bash
git clone https://github.com/ayankhanjoiya/sql-gpt.git
cd sql-gpt
pip install -r requirements.txt
```

### 2. Add your Groq API key

```bash
# Option A — .env file (local dev)
echo "GROQ_API_KEY=gsk_your_key_here" > .env

# Option B — Streamlit secrets (recommended)
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# then edit .streamlit/secrets.toml and paste your key
```

> Get a **free** Groq key (no credit card) at [console.groq.com](https://console.groq.com)

### 3. Create the sample database

```bash
python create_sample_db.py
```

### 4. Run

```bash
streamlit run streamlit_app.py
```

App opens at `http://localhost:8501`

---

## ☁️ Deploy to Streamlit Community Cloud (free)

1. Push your repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**
3. Set **Main file path** → `streamlit_app.py`
4. Click **Advanced settings → Secrets** and paste:
   ```toml
   GROQ_API_KEY = "gsk_your_key_here"
   ```
5. Click **Deploy** — live in ~60 seconds 🎉

---

## 🗄️ Database & Custom Data Support

| Database / Source | Status | How to Use |
|-------------------|--------|------------|
| **Sample Database** | ✅ Built-in | Instant connection to enterprise store dataset (customers, orders, products) |
| **Custom SQLite (`.db`)** | ✅ Upload | Upload your own `.db`, `.sqlite`, or `.sqlite3` file directly in the sidebar (up to 100MB) |
| **PostgreSQL** | ✅ Full | Enter host, port, database, and credentials in the sidebar |
| **MySQL** | ✅ Full | Enter host, port, database, and credentials in the sidebar |

> **Tip: Converting CSV or Excel to SQLite**  
> To query a CSV or Excel spreadsheet, run:
> ```python
> import pandas as pd, sqlite3
> df = pd.read_csv("my_data.csv")  # or pd.read_excel("my_data.xlsx")
> with sqlite3.connect("my_custom_data.db") as conn:
>     df.to_sql("my_table", conn, if_exists="replace", index=False)
> ```
> Then upload `my_custom_data.db` in the sidebar.

---

## 🤖 AI Models

| Model | Role | Context |
|-------|------|---------|
| `llama-3.1-8b-instant` | Primary (default, free for all keys) | 131k |
| `openai/gpt-oss-120b` | Flagship MoE reasoning | 131k |
| `openai/gpt-oss-20b` | Fast reasoning fallback | 131k |
| `qwen/qwen3.8-27b` | High capability reasoning | 131k |
| `llama-3.3-70b-versatile` | Enterprise tier | 131k |

---

## 📁 Project Structure

```
sql-gpt/
├── app.py                  ← Main Streamlit app
├── streamlit_app.py        ← Entry-point shim (Streamlit Cloud)
├── create_sample_db.py     ← Generates sample SQLite database
├── requirements.txt
├── Procfile                ← Railway deploy
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
└── src/
    ├── db/     base · sqlite · postgres · mysql · security
    ├── llm/    models · sql_chain · viz_engine
    └── ui/     styles · components
```

---

## ⚙️ Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | ✅ | Your Groq API key |
| `DATABASE_URL` | ❌ | Optional default DB connection string |

---

## 🤝 Contributing

PRs are welcome! Please open an issue first for large changes.

---

## 📄 License

[MIT](LICENSE) © Ayan Khan Joiya


## Data workspace interface

The application retains its Streamlit entry point and the existing Text-to-SQL pipeline. The workspace provides a compact database sidebar, model selector in the header, and per-response Insights / SQL / Data / Chart / Execution tabs. Open **Change database** or use **Attach data / change database** to choose SQLite, CSV/Excel, PostgreSQL or MySQL. The API key is in the sidebar's **Settings** section. SQL explanations are requested on demand from the SQL tab; the execution tab shows the measured stages. CSV and JSON exports retain original result precision.

Run from the extracted project folder with `python -m pip install -r requirements.txt` and `python -m streamlit run streamlit_app.py --server.port 8502` (or choose another available port). Streamlit 1.55+ is required for state-aware tabs; the upper bound keeps the requirement within the Python 3.10-compatible release family. Use the app's top-right **⋮** menu to choose Light, Dark or System. Native theme switching avoids partially recolored widgets; the sidebar Appearance section points to this control. No additional framework or persistent chat history is included.

This is a college-project prototype. The original SQL validator and LLM prompts are retained; they do not guarantee perfect security or answer accuracy. Existing model requests can transmit schema, selected sample rows and result previews to Groq. Use non-sensitive demonstration data, least-privilege database accounts, and review generated SQL and summaries. No live Groq or external server testing is asserted by this UI update.
