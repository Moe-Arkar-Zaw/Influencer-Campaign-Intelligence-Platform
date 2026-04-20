# Cortex Agent: combines Search + Analyst (NL->SQL) + AI_COMPLETE

"""
Cortex Agent: combines Search + Analyst (NL→SQL) + AI_COMPLETE
into a single natural language interface for campaign analytics.
"""
import json
import os
from dataclasses import dataclass, field #structured agent response  
from snowpark.utils.session import get_session # create snowpark session 
from snowpark.ai.cortex_search import semantic_search # cortex search 


@dataclass
class AgentResponse:
    question:       str
    search_hits:    list  = field(default_factory=list)
    generated_sql:  str   = ""
    sql_results:    list  = field(default_factory=list)
    narrative:      str   = ""
    error:          str   = ""


class CortexAgent:
    SEMANTIC_MODEL = "@ICIP_DB.RAW.CAMPAIGN_STAGE/semantic_model.yaml"

    def __init__(self):
        self.session = get_session(warehouse=os.environ["SNOWFLAKE_CORTEX_WH"])

    def answer(self, question: str) -> AgentResponse:
        resp = AgentResponse(question=question)
        try:
            # Step 1 — Semantic search for relevant context
            resp.search_hits = semantic_search(question, limit=3)

            # Step 2 — Cortex Analyst: natural language → SQL
            resp.generated_sql = self._nl_to_sql(question)

            # Step 3 — Execute generated SQL
            if resp.generated_sql:
                resp.sql_results = self._execute_sql(resp.generated_sql)

            # Step 4 — AI_COMPLETE synthesises everything into a narrative
            resp.narrative = self._synthesise(question, resp.search_hits, resp.sql_results)

        except Exception as e:
            resp.error = str(e)

        return resp

    def _nl_to_sql(self, question: str) -> str:
        try:
            result = self.session.sql(f"""
                SELECT SNOWFLAKE.CORTEX.ANALYST(
                    '{question.replace("'","''")}',
                    '{self.SEMANTIC_MODEL}'
                )::STRING AS sql_query
            """).collect()
            return (result[0]["SQL_QUERY"] or "").strip()
        except Exception:
            return ""

    def _execute_sql(self, sql: str) -> list[dict]:
        try:
            rows = self.session.sql(sql).limit(20).collect()
            return [r.as_dict() for r in rows]
        except Exception as e:
            return [{"_error": str(e)}]

    def _synthesise(self, question: str, hits: list, data: list) -> str:
        context_text = "\n".join(
            h.get("search_text", "")[:200] for h in hits[:3]
        )
        data_text = json.dumps(data[:5], indent=2, default=str)[:1500]

        prompt = f"""
You are an expert influencer marketing analyst.
A user asked: "{question}"

Relevant campaign context:
{context_text}

Query results (top 5 rows):
{data_text}

Write a clear, business-focused answer in 3-5 sentences.
Include specific numbers where available. Be concise and actionable.
""".strip()

        result = self.session.sql(f"""
            SELECT SNOWFLAKE.CORTEX.COMPLETE(
                'mistral-large2',
                '{prompt.replace("'","''")}') AS answer
        """).collect()
        return result[0]["ANSWER"]

    def close(self):
        self.session.close()