import streamlit as st
import pandas as pd
import sys
from pathlib import Path
from snowflake.snowpark.context import get_active_session

# Ensure local imports work when app is launched from project root or other runners
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))
PROJECT_ROOT = APP_DIR.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from components.kpi_cards import render_kpi_row
from components.charts import (
    engagement_by_platform, monthly_revenue_trend,
    top_influencers_chart, roi_scatter
)
from components.nl_query import render_nl_query_panel

# ── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="ICIP — Influencer Campaign Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session ────────────────────────────────────────────────────
@st.cache_resource
def get_session():
    try:
        return get_active_session()          # Streamlit-in-Snowflake
    except Exception:
        from snowpark.utils.session import get_session as _gs
        return _gs()                         # local dev fallback

session = get_session()

# ── Data loaders (cached 5 min) ────────────────────────────────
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
        SELECT platform_name, platform_category,
               ROUND(AVG(f.engagement_rate)*100,2) AS avg_engagement_pct,
               ROUND(AVG(f.roi)*100,1) AS avg_roi_pct,
               SUM(f.revenue_usd) AS total_revenue
        FROM ICIP_DB.ANALYTICS.FACT_CAMPAIGN_PERFORMANCE f
        JOIN ICIP_DB.ANALYTICS.DIM_PLATFORM p USING (platform_key)
        GROUP BY 1,2
    """).to_pandas()


@st.cache_data(ttl=300)
def load_monthly_trends():
    return session.sql(
        "SELECT * FROM ICIP_DB.GOLD.VW_MONTHLY_TRENDS ORDER BY year, month_num"
    ).to_pandas()


@st.cache_data(ttl=300)
def load_top_influencers():
    return session.sql(
        "SELECT * FROM ICIP_DB.GOLD.VW_TOP_INFLUENCERS ORDER BY avg_roi_pct DESC LIMIT 100"
    ).to_pandas()


# ── Sidebar filters ────────────────────────────────────────────
with st.sidebar:
    st.title("ICIP")
    st.caption("Influencer Campaign Intelligence Platform")
    st.divider()
    st.page_link("app.py", label="Overview")
    st.page_link("pages/02_influencers.py", label="Influencers")
    st.page_link("pages/03_platforms.py",   label="Platforms")
    st.page_link("pages/04_ai_insights.py", label="AI Insights")

# ── Main content ───────────────────────────────────────────────
st.title("Campaign Performance Overview")
st.caption("Live data from Snowflake · AI insights from Snowflake Cortex")

kpi = load_kpis()
render_kpi_row(kpi)
st.divider()

col1, col2 = st.columns(2)
with col1:
    st.subheader("Engagement by platform")
    st.plotly_chart(engagement_by_platform(load_platform_data()), use_container_width=True)

with col2:
    st.subheader("Monthly revenue trend")
    st.plotly_chart(monthly_revenue_trend(load_monthly_trends()), use_container_width=True)

col3, col4 = st.columns(2)
with col3:
    st.subheader("Top influencers by ROI")
    st.plotly_chart(top_influencers_chart(load_top_influencers(), "AVG_ROI_PCT"), use_container_width=True)

with col4:
    st.subheader("Engagement vs ROI (by platform)")
    st.plotly_chart(roi_scatter(load_top_influencers()), use_container_width=True)

st.divider()
render_nl_query_panel()