import json
import os
from snowpark.utils.session import get_session


def semantic_search(query: str, limit: int = 5) -> list[dict]:
    """Run Cortex Search and return structured results."""
    session = get_session(warehouse=os.environ["SNOWFLAKE_CORTEX_WH"])

    request_payload = json.dumps({"query": query, "limit": limit}).replace("'", "''")

    result = session.sql(f"""
        SELECT SNOWFLAKE.CORTEX.SEARCH_PREVIEW(
            'ICIP_DB.AI.CAMPAIGN_SEARCH',
            '{request_payload}'
        )::VARIANT AS payload
    """).collect() #Pull the result back into list of row 

    raw_payload = result[0]["PAYLOAD"]
    payload = raw_payload

    # SEARCH_PREVIEW can return VARIANTs that are already dict-like, or JSON strings
    # (sometimes double-encoded). Normalize to a dictionary.
    while isinstance(payload, str):
        payload = json.loads(payload or "{}")

    if not isinstance(payload, dict):
        payload = json.loads(str(payload) or "{}")

    hits = payload.get("results", [])
    session.close()
    return hits