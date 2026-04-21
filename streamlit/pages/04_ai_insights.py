import sys
from pathlib import Path

import streamlit as st
from snowflake.snowpark.context import get_active_session

PAGE_DIR = Path(__file__).resolve().parent
APP_DIR = PAGE_DIR.parent
PROJECT_ROOT = APP_DIR.parent

if str(APP_DIR) not in sys.path:
	sys.path.insert(0, str(APP_DIR))
if str(PROJECT_ROOT) not in sys.path:
	sys.path.insert(0, str(PROJECT_ROOT))

from components.nl_query import render_nl_query_panel


@st.cache_resource
def get_session():
	try:
		return get_active_session()
	except Exception:
		from snowpark.utils.session import get_session as _gs
		return _gs()


session = get_session()


@st.cache_data(ttl=300)
def load_parsed_reports():
	return session.sql("""
		SELECT source_file, campaign_name, platform, period, parsed_at
		FROM ICIP_DB.AI.PARSED_PDF_REPORTS
		ORDER BY parsed_at DESC
		LIMIT 50
	""").to_pandas()


with st.sidebar:
	st.title("ICIP")
	st.caption("Influencer Campaign Intelligence Platform")
	st.divider()
	st.page_link("app.py", label="Overview")
	st.page_link("pages/02_influencers.py", label="Influencers")
	st.page_link("pages/03_platforms.py", label="Platforms")
	st.page_link("pages/04_ai_insights.py", label="AI Insights")

st.title("AI Insights")
st.caption("Cortex Search + Analyst + Complete")

render_nl_query_panel()

st.divider()
st.subheader("Recently parsed PDF reports")
st.dataframe(load_parsed_reports(), use_container_width=True)
