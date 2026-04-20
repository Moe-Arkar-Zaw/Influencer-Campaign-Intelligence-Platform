-- DIMENSION TABLES
USE DATABASE ICIP_DB;
USE SCHEMA ANALYTICS;

-- DIM_CAMPAIGN
CREATE OR REPLACE TABLE DIM_CAMPAIGN AS
SELECT DISTINCT
    campaign_id,
    'Campaign ' || SUBSTR(campaign_id, 10) AS campaign_name,
    MIN(campaign_date) OVER (PARTITION BY campaign_id) AS start_date,
    MAX(campaign_date) OVER (PARTITION BY campaign_id) AS end_date
FROM ICIP_DB.STAGING.STG_CAMPAIGNS;