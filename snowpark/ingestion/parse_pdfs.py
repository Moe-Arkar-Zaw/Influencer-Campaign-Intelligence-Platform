import os
import glob
import base64
import json
from snowpark.utils.session import get_session

def parse_pdf_reports(pdf_dir: str = "data/raw/pdf_reports") -> list[dict]:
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
        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")

        # AI_PARSE_DOCUMENT returns structured extraction from the PDF
        result = session.sql(f"""
            SELECT
                SNOWFLAKE.CORTEX.AI_PARSE_DOCUMENT(
                    TO_FILE(@ICIP_DB.RAW.CAMPAIGN_STAGE, '{os.path.basename(path)}'),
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

        raw = json.loads(result[0]["PARSED"] or "{}")
        row = {
            "source_file":     os.path.basename(path),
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
                '{row["source_file"]}',
                '{row["campaign_name"].replace("'","''")}',
                '{row["platform"]}',
                '{row["period"]}',
                '{row["summary"].replace("'","''")}',
                '{row["key_findings"].replace("'","''")}',
                '{row["recommendations"].replace("'","''")}',
                PARSE_JSON('{json.dumps(raw).replace("'","''")}'),
                CURRENT_TIMESTAMP()
        """).collect()
        print(f"Parsed: {row['source_file']}")

    session.close()
    return parsed


if __name__ == "__main__":
    results = parse_pdf_reports()
    print(f"\nTotal PDFs parsed: {len(results)}")