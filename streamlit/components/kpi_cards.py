import streamlit as st


def render_kpi_row(kpi: dict) -> None:
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Avg Engagement",  f"{kpi['AVG_ENG_PCT']}%") # Displaying metrics 
    c2.metric("Avg ROI",         f"{kpi['AVG_ROI_PCT']}%")
    c3.metric("Total Revenue",   f"${kpi['TOTAL_REVENUE']:,.0f}")
    c4.metric("Total Spend",     f"${kpi['TOTAL_SPEND']:,.0f}")
    c5.metric("Conversions",     f"{int(kpi['TOTAL_CONVERSIONS']):,}")
    c6.metric("Campaigns",       f"{int(kpi['CAMPAIGN_COUNT']):,}")