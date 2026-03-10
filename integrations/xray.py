"""
Integración con Jira Xray Cloud v2.
Docs: https://docs.getxray.app/display/XRAYCLOUD/Import+Execution+Results+-+REST+v2
"""
import requests
from typing import List
from config import (
    XRAY_CLIENT_ID,
    XRAY_CLIENT_SECRET,
    XRAY_BASE_URL,
    JIRA_PROJECT_KEY,
)


def _get_token() -> str:
    """Obtiene Bearer token de Xray Cloud."""
    resp = requests.post(
        f"{XRAY_BASE_URL}/authenticate",
        json={"client_id": XRAY_CLIENT_ID, "client_secret": XRAY_CLIENT_SECRET},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()  # devuelve el token como string JSON


def _build_xray_test(tc: dict) -> dict:
    """Convierte un TestCase dict al formato Xray Cloud."""
    # Parsear pasos numerados "1. Acción\n2. Acción"
    raw_steps = str(tc.get("steps", ""))
    step_lines = [l.strip() for l in raw_steps.split("\n") if l.strip()]
    steps = []
    for line in step_lines:
        # Remove leading "1. ", "2. " etc.
        text = line.lstrip("0123456789.- ").strip() or line
        steps.append({
            "action": text,
            "data": "",
            "result": tc.get("expected_result", "")
        })

    if not steps:
        steps = [{"action": raw_steps, "data": "", "result": tc.get("expected_result", "")}]

    tags = [t.strip() for t in str(tc.get("tags", "")).split(",") if t.strip()]

    xray_priority_map = {"high": "High", "medium": "Medium", "low": "Low"}

    return {
        "testtype": "Manual",
        "project": {"key": JIRA_PROJECT_KEY},
        "summary": tc.get("title", ""),
        "description": (
            f"**Feature:** {tc.get('feature', '')}\n\n"
            f"**Descripción:** {tc.get('description', '')}\n\n"
            f"**Precondiciones:** {tc.get('preconditions', '')}"
        ),
        "priority": {"name": xray_priority_map.get(tc.get("priority", "medium"), "Medium")},
        "labels": tags,
        "steps": steps,
    }


def push_to_xray(test_cases: List[dict]) -> dict:
    """
    Envía una lista de casos de prueba a Jira Xray.
    Retorna: { "created": int, "errors": list, "keys": list }
    """
    if not XRAY_CLIENT_ID or not XRAY_CLIENT_SECRET:
        raise ValueError("XRAY_CLIENT_ID y XRAY_CLIENT_SECRET son requeridos.")

    token = _get_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    created_keys = []
    errors = []

    for tc in test_cases:
        payload = _build_xray_test(tc)
        try:
            resp = requests.post(
                f"{XRAY_BASE_URL}/import/test",
                json=payload,
                headers=headers,
                timeout=20,
            )
            resp.raise_for_status()
            data = resp.json()
            # Xray returns list of created issue keys
            if isinstance(data, list):
                created_keys.extend(data)
            elif isinstance(data, dict) and "key" in data:
                created_keys.append(data["key"])
        except requests.HTTPError as e:
            errors.append({"title": tc.get("title"), "error": str(e), "body": e.response.text})
        except Exception as e:
            errors.append({"title": tc.get("title"), "error": str(e)})

    return {
        "created": len(created_keys),
        "keys": created_keys,
        "errors": errors,
    }
