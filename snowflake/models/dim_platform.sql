-- DIMENSION TABLES
USE DATABASE ICIP_DB;
USE SCHEMA ANALYTICS;

-- DIM_PLATFORM
CREATE OR REPLACE TABLE DIM_PLATFORM AS
SELECT DISTINCT
	UPPER(REPLACE(platform, ' ', '_')) AS platform_key,
	platform                           AS platform_name,
	CASE platform
		WHEN 'Instagram' THEN 'Visual'
		WHEN 'YouTube'   THEN 'Long-form Video'
		WHEN 'TikTok'    THEN 'Short-form Video'
		WHEN 'Twitter'   THEN 'Microblog'
		WHEN 'LinkedIn'  THEN 'Professional'
		ELSE 'Other'
	END AS platform_category,
	CASE platform
		WHEN 'Instagram' THEN 'Meta'
		WHEN 'TikTok'    THEN 'ByteDance'
		WHEN 'YouTube'   THEN 'Google'
		WHEN 'Twitter'   THEN 'X Corp'
		WHEN 'LinkedIn'  THEN 'Microsoft'
		ELSE 'Other'
	END AS parent_company
FROM ICIP_DB.STAGING.STG_CAMPAIGNS;
