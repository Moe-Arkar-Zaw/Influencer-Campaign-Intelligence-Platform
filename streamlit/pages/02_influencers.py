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

from components.charts import top_influencers_chart, roi_scatter


@st.cache_resource
def get_session():
	try:
		return get_active_session()
	except Exception:
		from snowpark.utils.session import get_session as _gs
		return _gs()


session = get_session()


@st.cache_data(ttl=300)
def load_top_influencers():
	return session.sql(
		"SELECT * FROM ICIP_DB.GOLD.VW_TOP_INFLUENCERS ORDER BY avg_roi_pct DESC LIMIT 300"
	).to_pandas()


with st.sidebar:
	st.title("ICIP")
	st.caption("Influencer Campaign Intelligence Platform")
	st.divider()
	st.page_link("app.py", label="Overview")
	st.page_link("pages/02_influencers.py", label="Influencers")
	st.page_link("pages/03_platforms.py", label="Platforms")
	st.page_link("pages/04_ai_insights.py", label="AI Insights")

st.title("Influencers")

df = load_top_influencers()
metric = st.selectbox(
	"Sort metric",
	["AVG_ROI_PCT", "AVG_ENGAGEMENT_PCT", "TOTAL_REVENUE"],
	index=0,
)

c1, c2 = st.columns(2)
with c1:
	st.subheader("Top influencers")
	st.plotly_chart(top_influencers_chart(df, metric), use_container_width=True)

with c2:
	st.subheader("Engagement vs ROI")
	st.plotly_chart(roi_scatter(df), use_container_width=True)

st.subheader("Detailed table")
st.dataframe(df.sort_values(metric, ascending=False), use_container_width=True)
