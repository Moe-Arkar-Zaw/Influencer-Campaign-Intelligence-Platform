# ICIP PROJECT

Influencer Campaign Intelligence Platform (ICIP) built with:

- Snowflake (RAW → STAGING → ANALYTICS → GOLD)
- Snowpark Python scripts for ingestion and transformations
- Snowflake Cortex for AI search/summarization
- Streamlit for dashboard + natural-language insights

---

## What this project does

ICIP ingests campaign data (CSV + PDF reports), builds a star schema in Snowflake, creates analytical views, and serves an interactive Streamlit dashboard with AI-assisted querying.

Main capabilities:

- KPI and trend monitoring for influencer campaigns
- Influencer and platform comparison views
- Natural language Q&A using Cortex Search + Cortex COMPLETE
- PDF report parsing and storage into structured AI table

---

## Project structure

Key folders:

- `data/` — synthetic dataset + PDF generator
- `snowpark/ingestion/` — CSV/PDF loaders
- `snowpark/transformations/` — SQL pipeline runner
- `snowpark/ai/` — Cortex search/agent logic
- `snowflake/` — SQL models and views
- `streamlit/` — dashboard app and pages

---

## Requirements

Python 3.10+ recommended.

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Environment variables

Create a `.env` file in project root with:

```env
SNOWFLAKE_ACCOUNT=<account>
SNOWFLAKE_USER=<user>
SNOWFLAKE_PASSWORD=<password>
SNOWFLAKE_ROLE=<role>
SNOWFLAKE_DATABASE=ICIP_DB
SNOWFLAKE_SCHEMA=ANALYTICS

SNOWFLAKE_QUERY_WH=<warehouse_for_queries>
SNOWFLAKE_LOAD_WH=<warehouse_for_ingestion_transform>
SNOWFLAKE_CORTEX_WH=<warehouse_for_cortex>
```

Notes:

- `SNOWFLAKE_SCHEMA` defaults to `ANALYTICS` if not provided.
- Ensure role/warehouse permissions allow CREATE TABLE/VIEW and Cortex function usage.

---

## Quick start (recommended order)

1) (Optional) Regenerate local sample data

```bash
python data/generate_dataset.py
python data/generate_pdfs.py
```

2) Load CSV into Snowflake RAW

```bash
python snowpark/ingestion/load_csv.py
```

3) Parse PDFs into AI table

```bash
python snowpark/ingestion/parse_pdfs.py
```

4) Build star schema + GOLD views

```bash
python snowpark/transformations/build_star_schema.py
```

5) Launch dashboard

```bash
streamlit run streamlit/app.py
```

---

## Streamlit pages

Available pages:

- `Overview` (main app)
- `Influencers`
- `Platforms`
- `AI Insights`

If page clicks show stale behavior, stop all Streamlit processes and relaunch one instance.

---

## AI components

- `snowpark/ai/cortex_search.py`: calls `SNOWFLAKE.CORTEX.SEARCH_PREVIEW`
- `snowpark/ai/cortex_agent.py`: orchestrates search + SQL generation + completion
- `streamlit/components/nl_query.py`: UI panel for NL queries

Current behavior:

- Search call expects JSON string payload in `SEARCH_PREVIEW`.
- If analyst SQL generation returns empty, agent still returns narrative from available context.

---

## Known caveats / troubleshooting

### 1) `ModuleNotFoundError: No module named 'snowpark'`

Use project root as working directory and run scripts from root. The scripts already include project-root path bootstrapping, but running from random directories can still break imports.

### 2) `RequestsDependencyWarning` from Snowflake connector

This warning is non-fatal in current setup and does not block pipeline/dashboard execution.

### 3) PDF parsing and stage encryption

If Cortex PDF parse fails due to stage encryption constraints, ingestion falls back to local PDF parsing (`pypdf`) and still inserts structured rows into `ICIP_DB.AI.PARSED_PDF_REPORTS`.

### 4) Blank Streamlit pages

Pages now contain implemented content. If still blank, restart Streamlit and hard refresh browser.

---

## Useful commands

```bash
# Verify main scripts
python snowpark/ingestion/load_csv.py
python snowpark/ingestion/parse_pdfs.py
python snowpark/transformations/build_star_schema.py

# Run app
streamlit run streamlit/app.py
```

---

## Tech stack

- Python, Snowpark, Streamlit, Plotly, Pandas
- Snowflake SQL models + Cortex functions

