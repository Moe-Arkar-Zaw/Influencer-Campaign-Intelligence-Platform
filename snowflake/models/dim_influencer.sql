-- DIMENSION TABLES
USE DATABASE ICIP_DB;
USE SCHEMA ANALYTICS;

-- DIM_INFLUENCER
CREATE OR REPLACE TABLE DIM_INFLUENCER AS
SELECT DISTINCT
	influencer_id,
	influencer_name,
	niche,
	followers,
	CASE
		WHEN followers <    10000 THEN 'Nano'
		WHEN followers <   100000 THEN 'Micro'
		WHEN followers < 1000000 THEN 'Macro'
		ELSE                            'Mega'
	END AS influencer_tier,
	CURRENT_TIMESTAMP() AS dw_created_at
FROM ICIP_DB.STAGING.STG_CAMPAIGNS;
