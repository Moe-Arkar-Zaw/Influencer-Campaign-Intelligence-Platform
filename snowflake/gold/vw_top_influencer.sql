-- GOLD LAYER: aggregated views for dashboard
USE DATABASE ICIP_DB;
USE SCHEMA GOLD;

CREATE OR REPLACE VIEW VW_TOP_INFLUENCERS AS
SELECT
	i.influencer_id,
	i.influencer_name,
	i.niche,
	i.influencer_tier,
	p.platform_name,
	COUNT(*)                        AS campaign_count,
	ROUND(AVG(f.engagement_rate)*100, 2) AS avg_engagement_pct,
	ROUND(AVG(f.roi)*100, 1)        AS avg_roi_pct,
	SUM(f.conversions)              AS total_conversions,
	SUM(f.revenue_usd)              AS total_revenue,
	SUM(f.spend_usd)                AS total_spend
FROM ICIP_DB.ANALYTICS.FACT_CAMPAIGN_PERFORMANCE f
JOIN ICIP_DB.ANALYTICS.DIM_INFLUENCER i USING (influencer_id)
JOIN ICIP_DB.ANALYTICS.DIM_PLATFORM   p USING (platform_key)
GROUP BY 1,2,3,4,5;
