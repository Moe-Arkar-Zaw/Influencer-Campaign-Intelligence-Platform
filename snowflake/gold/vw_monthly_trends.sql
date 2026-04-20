-- GOLD LAYER: aggregated views for dashboard
USE DATABASE ICIP_DB;
USE SCHEMA GOLD;

CREATE OR REPLACE VIEW VW_MONTHLY_TRENDS AS
SELECT
    t.year,
    t.month_num,
    t.month_name,
    t.quarter_label,
    COUNT(*)                        AS campaign_count,
    ROUND(AVG(f.engagement_rate)*100, 2) AS avg_engagement_pct,
    ROUND(AVG(f.roi)*100, 1)        AS avg_roi_pct,
    SUM(f.revenue_usd)              AS total_revenue,
    SUM(f.conversions)              AS total_conversions
FROM ICIP_DB.ANALYTICS.FACT_CAMPAIGN_PERFORMANCE f
JOIN ICIP_DB.ANALYTICS.DIM_TIME t USING (date_key)
GROUP BY 1,2,3,4
ORDER BY 1,2;