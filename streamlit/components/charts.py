import plotly.express as px
import pandas as pd

# Engagement platform bar chart 
def engagement_by_platform(df: pd.DataFrame):
    return px.bar(
        df.sort_values("AVG_ENGAGEMENT_PCT", ascending=False),
        x="PLATFORM_NAME", y="AVG_ENGAGEMENT_PCT",
        color="PLATFORM_NAME",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        labels={"AVG_ENGAGEMENT_PCT": "Avg Engagement %", "PLATFORM_NAME": "Platform"},
        template="plotly_white",
    )


def monthly_revenue_trend(df: pd.DataFrame):
    return px.line(
        df, x="MONTH_NAME", y="TOTAL_REVENUE", color="YEAR",
        markers=True, template="plotly_white",
        labels={"TOTAL_REVENUE": "Revenue (USD)", "MONTH_NAME": "Month"},
    )


def top_influencers_chart(df: pd.DataFrame, metric: str = "AVG_ENGAGEMENT_PCT"):
    return px.bar(
        df.nlargest(15, metric),
        x=metric, y="INFLUENCER_NAME",
        orientation="h", color="INFLUENCER_TIER",
        template="plotly_white",
    )


def roi_scatter(df: pd.DataFrame):
    return px.scatter(
        df, x="AVG_ENGAGEMENT_PCT", y="AVG_ROI_PCT",
        color="PLATFORM_NAME", size="TOTAL_REVENUE",
        hover_data=["INFLUENCER_NAME", "NICHE"],
        template="plotly_white",
        labels={"AVG_ENGAGEMENT_PCT": "Avg Engagement %", "AVG_ROI_PCT": "Avg ROI %"},
    )