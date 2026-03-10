"""
Integración con Zephyr Scale Cloud (SmartBear).
Docs: https://support.smartbear.com/zephyr-scale-cloud/api-docs/
"""
import requests
from typing import List
from config import (
    ZEPHYR_API_TOKEN,
    ZEPHYR_BASE_URL,
    JIRA_PROJECT_KEY,
)

PRIORITY_MAP = {
    "high":   "High",
    "medium": "Normal",
    "low":    "Low",
}

STATUS_MAP = {
    "functional":   "Draft",
    "edge_case":    "Draft",
    "negative":     "Draft",
    "performance":  "Draft",
}


def _build_zephyr_test(tc: dict) -> dict:
    """Convierte un TestCase dict al formato Zephyr Scale."""
    raw_steps = str(tc.get("steps", ""))
    step_lines = [l.strip() for l in raw_steps.split("\n") if l.strip()]

    steps = []
    for line in step_lines:
        text = line.lstrip("0123456789.- ").strip() or line
        steps.append({
            "description": text,
            "testData": "",
            "expectedResult": tc.get("expected_result", ""),
        })

    if not steps:
        steps = [{
            "description": raw_steps,
            "testData": "",
            "expectedResult": tc.get("expected_result", ""),
        }]

    labels = [t.strip() for t in str(tc.get("tags", "")).split(",") if t.strip()]

    return {
        "projectKey": JIRA_PROJECT_KEY,
        "name": tc.get("title", ""),
        "objective": tc.get("description", ""),
        "precondition": tc.get("preconditions", ""),
        "labels": labels,
        "statusName": "Draft",
        "priorityName": PRIORITY_MAP.get(tc.get("priority", "medium"), "Normal"),
        "customFields": {
            "Feature": tc.get("feature", ""),
            "Type": tc.get("type", ""),
        },
        "testScript": {
            "type": "STEP_BY_STEP",
            "steps": steps,
        },
    }


def push_to_zephyr(test_cases: List[dict]) -> dict:
    """
    Envía una lista de casos de prueba a Zephyr Scale.
    Retorna: { "created": int, "errors": list, "keys": list }
    """
    if not ZEPHYR_API_TOKEN:
        raise ValueError("ZEPHYR_API_TOKEN es requerido.")

    headers = {
        "Authorization": f"Bearer {ZEPHYR_API_TOKEN}",
        "Content-Type": "application/json",
    }

    created_keys = []
    errors = []

    for tc in test_cases:
        payload = _build_zephyr_test(tc)
        try:
            resp = requests.post(
                f"{ZEPHYR_BASE_URL}/testcases",
                json=payload,
                headers=headers,
                timeout=20,
            )
            resp.raise_for_status()
            data = resp.json()
            key = data.get("key") or data.get("id", "")
            created_keys.append(str(key))
        except requests.HTTPError as e:
            errors.append({"title": tc.get("title"), "error": str(e), "body": e.response.text})
        except Exception as e:
            errors.append({"title": tc.get("title"), "error": str(e)})

    return {
        "created": len(created_keys),
        "keys": created_keys,
        "errors": errors,
    }
