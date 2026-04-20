import os 
from dotenv import load_dotenv 
from snowflake.snowpark import Session 

load_dotenv()

def get_session(warehouse: str = None) -> Session:
    """
    Returns a Snowpark session. Pass warehouse='ICIP_CORTEX_WH"
    for AI calls, leave None for the default query warehouse.
    """
    config = {
        "account": os.environ["SNOWFLAKE_ACCOUNT"],
        "user": os.environ["SNOWFLAKE_USER"],
        "password": os.environ["SNOWFLAKE_PASSWORD"],
        "role": os.environ["SNOWFLAKE_ROLE"],
        "database": os.environ["SNOWFLAKE_DATABASE"],
        "schema": os.environ.get("SNOWFLAKE_SCHEMA", "ANALYTICS"),
        "warehouse": warehouse or os.environ["SNOWFLAKE_QUERY_WH"],
    }
    return Session.builder.configs(config).create()