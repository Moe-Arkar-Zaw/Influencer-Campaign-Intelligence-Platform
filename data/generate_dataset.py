import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

np.random.seed(42)
random.seed(42)
N = 5000

PLATFORMS = ["Instagram", "YouTube", "TikTok", "Twitter", "LinkedIn"]
NICHES    = ["Fashion", "Tech", "Fitness", "Food", "Travel", "Gaming", "Finance"]
CAMPAIGN_NAMES = [f"Campaign_{i:03d}" for i in range(1, 201)]

rows = []
for i in range(N):
    platform      = random.choice(PLATFORMS)
    niche         = random.choice(NICHES)
    followers     = int(np.random.lognormal(11, 1.5))  # realistic skew
    impressions   = int(followers * np.random.uniform(0.05, 0.8))
    clicks        = int(impressions * np.random.uniform(0.01, 0.12))
    conversions   = int(clicks    * np.random.uniform(0.01, 0.25))
    spend         = round(np.random.uniform(500, 50_000), 2)
    revenue       = round(spend   * np.random.uniform(0.3, 6.0), 2)
    eng_rate      = round(np.random.uniform(0.008, 0.18), 5)
    sentiment     = round(np.random.uniform(-0.5, 1.0), 4)
    campaign_date = datetime(2023, 1, 1) + timedelta(days=random.randint(0, 729))

    rows.append({
        "influencer_id":   f"INF_{i:05d}",
        "influencer_name": f"Creator_{random.randint(1000,9999)}",
        "platform":        platform,
        "niche":           niche,
        "followers":       min(followers, 10_000_000),
        "campaign_id":     random.choice(CAMPAIGN_NAMES),
        "campaign_date":   campaign_date.strftime("%Y-%m-%d"),
        "impressions":     impressions,
        "clicks":          clicks,
        "conversions":     conversions,
        "spend_usd":       spend,
        "revenue_usd":     revenue,
        "engagement_rate": eng_rate,
        "sentiment_score": sentiment,
        "roi":             round((revenue - spend) / spend, 5),
        "ctr":             round(clicks / max(impressions, 1), 6),
        "cvr":             round(conversions / max(clicks, 1), 6),
    })

df = pd.DataFrame(rows)
df.to_csv("data/raw/influencer_campaigns.csv", index=False)
print(f"Generated {N} rows → data/raw/influencer_campaigns.csv")
print(df.describe().T[["mean", "min", "max"]])