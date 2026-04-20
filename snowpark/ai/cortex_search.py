import json
import os
from snowpark.utils.session import get_session


def semantic_search(query: str, limit: int = 5) -> list[dict]:
    """Run Cortex Search and return structured results."""
    session = get_session(warehouse=os.environ["SNOWFLAKE_CORTEX_WH"])

    result = session.sql(f"""
        SELECT SNOWFLAKE.CORTEX.SEARCH_PREVIEW(
            'ICIP_DB.AI.CAMPAIGN_SEARCH',
            OBJECT_CONSTRUCT('query', '{query.replace("'", "''")}', 'limit', {limit})
        )::VARIANT AS payload
    """).collect() #Pull the result back into list of row 

    payload = json.loads(result[0]["PAYLOAD"] or "{}")
    hits = payload.get("results", [])
    session.close()
    return hits