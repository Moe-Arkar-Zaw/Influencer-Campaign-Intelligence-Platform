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

from components.charts import engagement_by_platform


@st.cache_resource
def get_session():
	try:
		return get_active_session()
	except Exception:
		from snowpark.utils.session import get_session as _gs
		return _gs()


session = get_session()


@st.cache_data(ttl=300)
def load_platform_comparison():
	return session.sql(
		"SELECT * FROM ICIP_DB.GOLD.VW_PLATFORM_COMPARISON ORDER BY total_revenue DESC"
	).to_pandas()


with st.sidebar:
	st.title("ICIP")
	st.caption("Influencer Campaign Intelligence Platform")
	st.divider()
	st.page_link("app.py", label="Overview")
	st.page_link("pages/02_influencers.py", label="Influencers")
	st.page_link("pages/03_platforms.py", label="Platforms")
	st.page_link("pages/04_ai_insights.py", label="AI Insights")

st.title("Platforms")

df = load_platform_comparison()

st.subheader("Platform engagement")
st.plotly_chart(engagement_by_platform(df), use_container_width=True)

st.subheader("Platform comparison table")
st.dataframe(df, use_container_width=True)
