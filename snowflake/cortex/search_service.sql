CREATE OR REPLACE TABLE ANALYTICS.CAMPAIGN_SEARCH_DOCS AS 
SELECT 
f.campaign_id, 
f.influencer_id,
i.influencer_name, 
i.niche
p.platform_name,
i.influencer_tier,
f.engagement_rate,
f.roi,
f.impressions,
t.year, 
t.quarter, 
t.month_name,
CONCAT(
    'Influencer', i.influencer_name, '()'
)