-- FACT TABLE
USE DATABASE ICIP_DB;
USE SCHEMA ANALYTICS;

CREATE OR REPLACE TABLE FACT_CAMPAIGN_PERFORMANCE AS
SELECT
	s.campaign_id,
	s.influencer_id,
	UPPER(REPLACE(s.platform, ' ', '_'))  AS platform_key,
	s.campaign_date                        AS date_key,
	s.impressions,
	s.clicks,
	s.conversions,
	s.spend_usd,
	s.revenue_usd,
	s.engagement_rate,
	s.sentiment_score,
	s.roi,
	s.ctr,
	s.cvr,
	CURRENT_TIMESTAMP()                    AS updated_at
FROM ICIP_DB.STAGING.STG_CAMPAIGNS s;

-- Validate referential integrity (should return 0)
SELECT COUNT(*) AS orphaned_influencers
FROM FACT_CAMPAIGN_PERFORMANCE f
LEFT JOIN DIM_INFLUENCER i USING (influencer_id)
WHERE i.influencer_id IS NULL;
