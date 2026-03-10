from databricks import sql
from typing import List
from models.test_case import TestCase
from config import (
    DATABRICKS_SERVER_HOSTNAME,
    DATABRICKS_HTTP_PATH,
    DATABRICKS_ACCESS_TOKEN,
    DATABRICKS_CATALOG,
    DATABRICKS_SCHEMA,
)

TABLE = f"`{DATABRICKS_CATALOG}`.`{DATABRICKS_SCHEMA}`.`test_cases`"


def _get_conn():
    return sql.connect(
        server_hostname=DATABRICKS_SERVER_HOSTNAME,
        http_path=DATABRICKS_HTTP_PATH,
        access_token=DATABRICKS_ACCESS_TOKEN,
    )


def _ensure_table(cursor):
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABLE} (
            id STRING,
            title STRING,
            description STRING,
            feature STRING,
            type STRING,
            priority STRING,
            preconditions STRING,
            steps STRING,
            expected_result STRING,
            tags STRING,
            created_at STRING
        )
        USING DELTA
    """)


def save_test_cases(test_cases: List[TestCase]) -> int:
    with _get_conn() as conn:
        with conn.cursor() as cursor:
            _ensure_table(cursor)
            for tc in test_cases:
                d = tc.to_dict()
                # Delete existing by id to upsert
                cursor.execute(f"DELETE FROM {TABLE} WHERE id = ?", [d["id"]])
                cursor.execute(f"""
                    INSERT INTO {TABLE} VALUES (
                        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                    )
                """, [
                    d["id"], d["title"], d["description"], d["feature"],
                    d["type"], d["priority"], d["preconditions"], d["steps"],
                    d["expected_result"], d["tags"], d["created_at"]
                ])
    return len(test_cases)


def get_test_cases(feature: str = None, limit: int = 50) -> list:
    with _get_conn() as conn:
        with conn.cursor() as cursor:
            _ensure_table(cursor)
            if feature:
                cursor.execute(
                    f"SELECT * FROM {TABLE} WHERE LOWER(feature) LIKE ? ORDER BY created_at DESC LIMIT {limit}",
                    [f"%{feature.lower()}%"]
                )
            else:
                cursor.execute(
                    f"SELECT * FROM {TABLE} ORDER BY created_at DESC LIMIT {limit}"
                )
            cols = [d[0] for d in cursor.description]
            return [dict(zip(cols, row)) for row in cursor.fetchall()]


def search_test_cases(query: str, limit: int = 20) -> list:
    q = f"%{query.lower()}%"
    with _get_conn() as conn:
        with conn.cursor() as cursor:
            _ensure_table(cursor)
            cursor.execute(f"""
                SELECT * FROM {TABLE}
                WHERE LOWER(title) LIKE ?
                   OR LOWER(description) LIKE ?
                   OR LOWER(feature) LIKE ?
                   OR LOWER(tags) LIKE ?
                ORDER BY created_at DESC LIMIT {limit}
            """, [q, q, q, q])
            cols = [d[0] for d in cursor.description]
            return [dict(zip(cols, row)) for row in cursor.fetchall()]
