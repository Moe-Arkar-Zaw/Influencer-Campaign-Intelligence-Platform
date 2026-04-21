"""
Orchestrates the full RAW → STAGING → ANALYTICS → GOLD pipeline.
Run this after every new data load.
"""
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from snowpark.utils.session import get_session

SQL_DIR = Path(__file__).parent.parent.parent / "snowflake"

def execute_sql_file(session, path: Path) -> None:
    try:
        sql = path.read_text()
    except FileNotFoundError:
        print(f"  SKIP: local file not found ({path.name}); object may exist only in Snowsight")
        return
    # Split on semicolons, skip empty statements
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    for stmt in statements:
        session.sql(stmt).collect()
        print(f"  OK: {stmt[:60]}...")

def run_pipeline() -> None:
    session = get_session(warehouse=os.environ["SNOWFLAKE_LOAD_WH"])
    print("=== ICIP Transformation Pipeline ===")

    steps = [
        ("STAGING",    SQL_DIR / "staging"  / "stg_campaigns.sql"),
        ("DIM tables", SQL_DIR / "models"   / "dim_influencer.sql"),
        ("DIM tables", SQL_DIR / "models"   / "dim_platform.sql"),
        ("DIM tables", SQL_DIR / "models"   / "dim_campaign.sql"),
        ("DIM tables", SQL_DIR / "models"   / "dim_time.sql"),
        ("FACT table", SQL_DIR / "models"   / "fact_campaign_performance.sql"),
        ("GOLD views", SQL_DIR / "gold"     / "vw_top_influencer.sql"),
        ("GOLD views", SQL_DIR / "gold"     / "vw_platform_comparison.sql"),
        ("GOLD views", SQL_DIR / "gold"     / "vw_monthly_trends.sql"),
    ]

    for label, path in steps:
        print(f"\n--- {label}: {path.name} ---")
        execute_sql_file(session, path)

    # Row count summary
    counts = session.sql("""
        SELECT 'FACT' AS tbl, COUNT(*) AS n FROM ICIP_DB.ANALYTICS.FACT_CAMPAIGN_PERFORMANCE
        UNION ALL SELECT 'DIM_INFLUENCER', COUNT(*) FROM ICIP_DB.ANALYTICS.DIM_INFLUENCER
        UNION ALL SELECT 'DIM_PLATFORM',   COUNT(*) FROM ICIP_DB.ANALYTICS.DIM_PLATFORM
        UNION ALL SELECT 'DIM_TIME',       COUNT(*) FROM ICIP_DB.ANALYTICS.DIM_TIME
    """).collect()

    print("\n=== Pipeline complete — row counts ===")
    for r in counts:
        print(f"  {r['TBL']:<18} {r['N']:>8,} rows")

    session.close()


if __name__ == "__main__":
    run_pipeline()