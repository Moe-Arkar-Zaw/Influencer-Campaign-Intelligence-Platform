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

from components.kpi_cards import render_kpi_row
from components.charts import engagement_by_platform, monthly_revenue_trend


@st.cache_resource
def get_session():
	try:
		return get_active_session()
	except Exception:
		from snowpark.utils.session import get_session as _gs
		return _gs()


session = get_session()


@st.cache_data(ttl=300)
def load_kpis():
	return session.sql("""
		SELECT
			ROUND(AVG(engagement_rate)*100, 2) AS avg_eng_pct,
			ROUND(AVG(roi)*100, 1)             AS avg_roi_pct,
			SUM(revenue_usd)                   AS total_revenue,
			SUM(spend_usd)                     AS total_spend,
			SUM(conversions)                   AS total_conversions,
			COUNT(DISTINCT campaign_id)        AS campaign_count
		FROM ICIP_DB.ANALYTICS.FACT_CAMPAIGN_PERFORMANCE
	""").to_pandas().iloc[0].to_dict()


@st.cache_data(ttl=300)
def load_platform_data():
	return session.sql("""
		SELECT
			p.platform_name,
			p.platform_category,
			ROUND(AVG(f.engagement_rate) * 100, 2) AS avg_engagement_pct,
			ROUND(AVG(f.roi) * 100, 1)             AS avg_roi_pct,
			SUM(f.revenue_usd)                     AS total_revenue
		FROM ICIP_DB.ANALYTICS.FACT_CAMPAIGN_PERFORMANCE f
		JOIN ICIP_DB.ANALYTICS.DIM_PLATFORM p USING (platform_key)
		GROUP BY 1, 2
	""").to_pandas()


@st.cache_data(ttl=300)
def load_monthly_trends():
	return session.sql(
		"SELECT * FROM ICIP_DB.GOLD.VW_MONTHLY_TRENDS ORDER BY year, month_num"
	).to_pandas()


with st.sidebar:
	st.title("ICIP")
	st.caption("Influencer Campaign Intelligence Platform")
	st.divider()
	st.page_link("app.py", label="Overview")
	st.page_link("pages/01_overview.py", label="Overview (Page)")
	st.page_link("pages/02_influencers.py", label="Influencers")
	st.page_link("pages/03_platforms.py", label="Platforms")
	st.page_link("pages/04_ai_insights.py", label="AI Insights")

st.title("Overview")
st.caption("Summary dashboard view")

render_kpi_row(load_kpis())
st.divider()

c1, c2 = st.columns(2)
with c1:
	st.subheader("Engagement by platform")
	st.plotly_chart(engagement_by_platform(load_platform_data()), use_container_width=True)

with c2:
	st.subheader("Monthly revenue trend")
	st.plotly_chart(monthly_revenue_trend(load_monthly_trends()), use_container_width=True)
