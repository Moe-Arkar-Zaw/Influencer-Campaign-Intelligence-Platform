-- DIMENSION TABLES
USE DATABASE ICIP_DB;
USE SCHEMA ANALYTICS;

-- DIM_TIME
CREATE OR REPLACE TABLE DIM_TIME AS
SELECT DISTINCT
	campaign_date                   AS date_key,
	YEAR(campaign_date)             AS year,
	QUARTER(campaign_date)          AS quarter,
	MONTH(campaign_date)            AS month_num,
	MONTHNAME(campaign_date)        AS month_name,
	WEEK(campaign_date)             AS week_num,
	DAYOFWEEK(campaign_date)        AS day_of_week,
	DAYNAME(campaign_date)          AS day_name,
	CASE WHEN DAYOFWEEK(campaign_date) IN (0,6) THEN TRUE ELSE FALSE END AS is_weekend,
	CONCAT('Q', QUARTER(campaign_date), ' ', YEAR(campaign_date)) AS quarter_label
FROM ICIP_DB.STAGING.STG_CAMPAIGNS;
