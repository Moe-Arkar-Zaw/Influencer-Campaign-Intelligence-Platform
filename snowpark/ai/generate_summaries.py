import os
from snowpark.utils.session import get_session


def generate_campaign_summary(campaign_id: str) -> str:
    session = get_session(warehouse=os.environ["SNOWFLAKE_CORTEX_WH"])

    data = session.sql(f"""
        SELECT
            f.campaign_id,
            i.influencer_name, i.influencer_tier, i.niche,
            p.platform_name,
            f.impressions, f.clicks, f.conversions,
            ROUND(f.engagement_rate*100, 2) AS eng_pct,
            ROUND(f.roi*100, 1) AS roi_pct,
            f.spend_usd, f.revenue_usd
        FROM ICIP_DB.ANALYTICS.FACT_CAMPAIGN_PERFORMANCE f
        JOIN ICIP_DB.ANALYTICS.DIM_INFLUENCER i USING (influencer_id)
        JOIN ICIP_DB.ANALYTICS.DIM_PLATFORM   p USING (platform_key)
        WHERE f.campaign_id = '{campaign_id}'
        LIMIT 1
    """).collect()

    if not data:
        return "No data found for this campaign."

    r = data[0]
    prompt = f"""
You are a senior digital marketing analyst at a global agency.
Write a professional campaign performance summary (3 sentences) followed by
exactly 3 numbered optimization recommendations.

Campaign data:
- Campaign ID: {r['CAMPAIGN_ID']}
- Influencer: {r['INFLUENCER_NAME']} ({r['INFLUENCER_TIER']}-tier, {r['NICHE']})
- Platform: {r['PLATFORM_NAME']}
- Impressions: {r['IMPRESSIONS']:,}  |  Clicks: {r['CLICKS']:,}  |  Conversions: {r['CONVERSIONS']:,}
- Engagement rate: {r['ENG_PCT']}%  |  ROI: {r['ROI_PCT']}%
- Spend: ${r['SPEND_USD']:,.0f}  |  Revenue: ${r['REVENUE_USD']:,.0f}

Format exactly as:
**Summary:** <3 sentences>
**Recommendations:**
1. <action>
2. <action>
3. <action>
""".strip()

    result = session.sql(f"""
        SELECT SNOWFLAKE.CORTEX.COMPLETE(
            'mistral-large2',
            '{prompt.replace("'", "''")}'
        ) AS summary
    """).collect()

    session.close()
    return result[0]["SUMMARY"]


def generate_platform_insight(platform_name: str) -> str:
    session = get_session(warehouse=os.environ["SNOWFLAKE_CORTEX_WH"])

    stats = session.sql(f"""
        SELECT
            ROUND(AVG(f.engagement_rate)*100,2) AS avg_eng,
            ROUND(AVG(f.roi)*100,1)             AS avg_roi,
            SUM(f.conversions)                  AS total_conv,
            COUNT(DISTINCT f.influencer_id)     AS influencer_count
        FROM ICIP_DB.ANALYTICS.FACT_CAMPAIGN_PERFORMANCE f
        JOIN ICIP_DB.ANALYTICS.DIM_PLATFORM p USING (platform_key)
        WHERE p.platform_name = '{platform_name}'
    """).collect()[0]

    prompt = f"""
In 2 sentences, describe the performance of {platform_name} campaigns.
Data: {stats['AVG_ENG']}% avg engagement, {stats['AVG_ROI']}% avg ROI,
{stats['TOTAL_CONV']:,} total conversions, {stats['INFLUENCER_COUNT']} influencers.
Be specific and business-focused.
""".strip()

    result = session.sql(f"""
        SELECT SNOWFLAKE.CORTEX.COMPLETE('mistral-large2', '{prompt.replace("'","''")}') AS insight
    """).collect()

    session.close()
    return result[0]["INSIGHT"]