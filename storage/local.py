import duckdb
import pandas as pd
from pathlib import Path
from typing import List
from models.test_case import TestCase
from config import LOCAL_DB_PATH

Path(LOCAL_DB_PATH).parent.mkdir(parents=True, exist_ok=True)


def _get_conn():
    conn = duckdb.connect(LOCAL_DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS test_cases (
            id VARCHAR PRIMARY KEY,
            title VARCHAR,
            description VARCHAR,
            feature VARCHAR,
            type VARCHAR,
            priority VARCHAR,
            preconditions VARCHAR,
            steps VARCHAR,
            expected_result VARCHAR,
            tags VARCHAR,
            created_at VARCHAR
        )
    """)
    return conn


def save_test_cases(test_cases: List[TestCase]) -> int:
    conn = _get_conn()
    saved = 0
    for tc in test_cases:
        d = tc.to_dict()
        conn.execute("""
            INSERT OR REPLACE INTO test_cases VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, [
            d["id"], d["title"], d["description"], d["feature"],
            d["type"], d["priority"], d["preconditions"], d["steps"],
            d["expected_result"], d["tags"], d["created_at"]
        ])
        saved += 1
    conn.close()
    return saved


def get_test_cases(feature: str = None, limit: int = 50) -> List[dict]:
    conn = _get_conn()
    if feature:
        result = conn.execute(
            "SELECT * FROM test_cases WHERE LOWER(feature) LIKE ? ORDER BY created_at DESC LIMIT ?",
            [f"%{feature.lower()}%", limit]
        ).fetchdf()
    else:
        result = conn.execute(
            "SELECT * FROM test_cases ORDER BY created_at DESC LIMIT ?",
            [limit]
        ).fetchdf()
    conn.close()
    return result.to_dict(orient="records")


def search_test_cases(query: str, limit: int = 20) -> List[dict]:
    conn = _get_conn()
    q = f"%{query.lower()}%"
    result = conn.execute("""
        SELECT * FROM test_cases
        WHERE LOWER(title) LIKE ?
           OR LOWER(description) LIKE ?
           OR LOWER(feature) LIKE ?
           OR LOWER(tags) LIKE ?
        ORDER BY created_at DESC LIMIT ?
    """, [q, q, q, q, limit]).fetchdf()
    conn.close()
    return result.to_dict(orient="records")
