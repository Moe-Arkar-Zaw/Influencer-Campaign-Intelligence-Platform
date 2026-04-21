import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from snowpark.utils.session import get_session

def load_campaigns_csv(local_path: str) -> int:
    session = get_session(warehouse=os.environ["SNOWFLAKE_LOAD_WH"])
    session.use_schema("RAW")

    # PUT file to stage
    put_result = session.file.put(
        local_path,
        "@ICIP_DB.RAW.CAMPAIGN_STAGE",
        auto_compress=False,
        overwrite=True,
    )
    print(f"PUT result: {put_result}")

    # Create raw table from stage
    session.sql("""
        CREATE OR REPLACE TABLE ICIP_DB.RAW.RAW_CAMPAIGNS (
            influencer_id   STRING,
            influencer_name STRING,
            platform        STRING,
            niche           STRING,
            followers       INTEGER,
            campaign_id     STRING,
            campaign_date   DATE,
            impressions     INTEGER,
            clicks          INTEGER,
            conversions     INTEGER,
            spend_usd       FLOAT,
            revenue_usd     FLOAT,
            engagement_rate FLOAT,
            sentiment_score FLOAT,
            roi             FLOAT,
            ctr             FLOAT,
            cvr             FLOAT,
            _loaded_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
        )
    """).collect()

    # COPY INTO raw table
    copy_result = session.sql("""
        COPY INTO ICIP_DB.RAW.RAW_CAMPAIGNS (
            influencer_id, influencer_name, platform, niche, followers,
            campaign_id, campaign_date, impressions, clicks, conversions,
            spend_usd, revenue_usd, engagement_rate, sentiment_score,
            roi, ctr, cvr
        )
        FROM @ICIP_DB.RAW.CAMPAIGN_STAGE
        FILE_FORMAT = (FORMAT_NAME = 'ICIP_DB.RAW.CSV_FF')
        ON_ERROR = 'CONTINUE'
        PURGE = FALSE
    """).collect()

    row_count = session.sql("SELECT COUNT(*) AS n FROM ICIP_DB.RAW.RAW_CAMPAIGNS").collect()[0]["N"]
    print(f"Loaded {row_count:,} rows into RAW.RAW_CAMPAIGNS")
    session.close()
    return row_count


if __name__ == "__main__":
    csv_path = PROJECT_ROOT / "data" / "raw" / "influencer_campaigns.csv"
    load_campaigns_csv(str(csv_path))