-- STAGING: clean, typed version of raw data
USE ROLE ICIP_ENGINEER;
USE DATABASE ICIP_DB;
USE SCHEMA STAGING;

-- TRIM -> removes leading/trailing spaces 
-- INITCAP -> standardizing case 

-- Numeric sanity checks (no negative): if value is negative, unchanged
CREATE OR REPLACE TABLE STG_CAMPAIGNS AS
SELECT
		influencer_id,
		INITCAP(TRIM(influencer_name))   AS influencer_name,
		INITCAP(TRIM(platform))          AS platform,
		INITCAP(TRIM(niche))             AS niche,
		GREATEST(followers, 0)           AS followers,
		campaign_id,
		campaign_date,
		GREATEST(impressions, 0)         AS impressions,
		GREATEST(clicks, 0)              AS clicks,
		GREATEST(conversions, 0)         AS conversions,
		GREATEST(spend_usd, 0)           AS spend_usd,
		GREATEST(revenue_usd, 0)         AS revenue_usd,
		ROUND(engagement_rate, 6)        AS engagement_rate,
		ROUND(sentiment_score, 4)        AS sentiment_score,
		ROUND(roi, 5)                    AS roi,
		ROUND(ctr, 6)                    AS ctr,
		ROUND(cvr, 6)                    AS cvr
FROM ICIP_DB.RAW.RAW_CAMPAIGNS
WHERE campaign_date IS NOT NULL
	AND impressions   > 0
	AND influencer_id IS NOT NULL;

-- Quick row count check
SELECT COUNT(*) AS staged_rows FROM STG_CAMPAIGNS;
-- Spot-check for nulls
SELECT COUNT(*) AS null_check FROM STG_CAMPAIGNS WHERE influencer_id IS NULL OR campaign_date IS NULL;
