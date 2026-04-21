import os
import glob
import json
import sys
import re
from pathlib import Path

from pypdf import PdfReader
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from snowpark.utils.session import get_session


def _sql_escape(value: str) -> str:
    return str(value).replace("'", "''")

def parse_pdf_reports(pdf_dir: str | None = None) -> list[dict]:
    if pdf_dir is None:
        pdf_dir = str(PROJECT_ROOT / "data" / "raw" / "pdf_reports")

    session = get_session(warehouse=os.environ["SNOWFLAKE_CORTEX_WH"])
    session.use_schema("AI")

    session.sql("""
        CREATE TABLE IF NOT EXISTS ICIP_DB.AI.PARSED_PDF_REPORTS (
            source_file      STRING,
            campaign_name    STRING,
            platform         STRING,
            period           STRING,
            summary          STRING,
            key_findings     STRING,
            recommendations  STRING,
            raw_json         VARIANT,
            parsed_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
        )
    """).collect()

    parsed = []
    for path in glob.glob(f"{pdf_dir}/*.pdf"):
        file_name = os.path.basename(path)
        session.file.put(
            path,
            "@ICIP_DB.RAW.CAMPAIGN_STAGE",
            auto_compress=False,
            overwrite=True,
        )

        # AI_PARSE_DOCUMENT returns structured extraction from the PDF
        try:
            result = session.sql(f"""
                SELECT
                    SNOWFLAKE.CORTEX.AI_PARSE_DOCUMENT(
                        TO_FILE('@ICIP_DB.RAW.CAMPAIGN_STAGE', '{file_name}'),
                        OBJECT_CONSTRUCT(
                            'mode', 'LAYOUT',
                            'fields', ARRAY_CONSTRUCT(
                                OBJECT_CONSTRUCT('name', 'campaign_name',   'type', 'string'),
                                OBJECT_CONSTRUCT('name', 'platform',        'type', 'string'),
                                OBJECT_CONSTRUCT('name', 'period',          'type', 'string'),
                                OBJECT_CONSTRUCT('name', 'summary',         'type', 'string'),
                                OBJECT_CONSTRUCT('name', 'key_findings',    'type', 'string'),
                                OBJECT_CONSTRUCT('name', 'recommendations', 'type', 'string')
                            )
                        )
                    ) AS parsed
            """).collect()
        except Exception as exc:
            message = str(exc)
            if "Client Side Encryption" in message:
                local = _parse_pdf_locally(path)
                row = {
                    "source_file": file_name,
                    "campaign_name": local.get("campaign_name", ""),
                    "platform": local.get("platform", ""),
                    "period": local.get("period", ""),
                    "summary": local.get("summary", ""),
                    "key_findings": local.get("key_findings", ""),
                    "recommendations": local.get("recommendations", ""),
                }
                raw = {
                    "campaign_name": row["campaign_name"],
                    "platform": row["platform"],
                    "period": row["period"],
                    "summary": row["summary"],
                    "key_findings": row["key_findings"],
                    "recommendations": row["recommendations"],
                }
                print(f"Fallback local parse used for {file_name} (stage encryption limitation).")
                parsed.append(row)
            else:
                raise
        else:
            raw = json.loads(result[0]["PARSED"] or "{}")
            row = {
                "source_file":     file_name,
                "campaign_name":   raw.get("campaign_name", ""),
                "platform":        raw.get("platform", ""),
                "period":          raw.get("period", ""),
                "summary":         raw.get("summary", ""),
                "key_findings":    raw.get("key_findings", ""),
                "recommendations": raw.get("recommendations", ""),
            }
            parsed.append(row)

        # Insert into Snowflake
        session.sql(f"""
            INSERT INTO ICIP_DB.AI.PARSED_PDF_REPORTS
            SELECT
                '{_sql_escape(row["source_file"])}',
                '{_sql_escape(row["campaign_name"])}',
                '{_sql_escape(row["platform"])}',
                '{_sql_escape(row["period"])}',
                '{_sql_escape(row["summary"])}',
                '{_sql_escape(row["key_findings"])}',
                '{_sql_escape(row["recommendations"])}',
                PARSE_JSON('{_sql_escape(json.dumps(raw))}'),
                CURRENT_TIMESTAMP()
        """).collect()
        print(f"Parsed: {row['source_file']}")

    session.close()
    return parsed

def _parse_pdf_locally(path: str) -> dict:
    reader = PdfReader(path)
    text = "\n".join((page.extract_text() or "") for page in reader.pages).strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]

    title = lines[0] if lines else ""
    body = " ".join(lines[1:]).strip()

    platform_match = re.search(r"(Instagram|YouTube|TikTok|Twitter|LinkedIn)", title, re.IGNORECASE)
    period_match = re.search(r"(Q[1-4]\s+\d{4})", title, re.IGNORECASE)

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", body) if s.strip()]
    summary = " ".join(sentences[:2]) if sentences else body
    recommendations = next((s for s in sentences if "recommend" in s.lower()), "")

    return {
        "campaign_name": title,
        "platform": platform_match.group(1) if platform_match else "",
        "period": period_match.group(1) if period_match else "",
        "summary": summary,
        "key_findings": body,
        "recommendations": recommendations,
        "raw_text": text,
    }

if __name__ == "__main__":
    results = parse_pdf_reports()
    print(f"\nTotal PDFs parsed: {len(results)}")