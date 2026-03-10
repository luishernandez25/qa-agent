import json
import litellm
from models.test_case import TestCase
from agent.tools import TOOLS
import storage
from export.excel import generate_excel
from integrations.xray import push_to_xray
from integrations.zephyr import push_to_zephyr
from config import AI_API_KEY, AI_MODEL, AI_BASE_URL

# Silencia logs de litellm en producción
litellm.set_verbose = False

SYSTEM_PROMPT = """Eres un experto en QA (Quality Assurance) con amplia experiencia en diseño de casos de prueba.

Tu objetivo es ayudar a generar casos de prueba completos, bien estructurados y útiles para el equipo de desarrollo.

Cuando el usuario describa una funcionalidad, un bug o un escenario:
1. Analiza el contexto cuidadosamente
2. Genera casos de prueba variados: funcionales (happy path), edge cases, casos negativos y de error
3. Asegúrate de que los pasos sean claros y reproducibles
4. Guarda siempre los casos generados usando la herramienta generate_test_cases

Si el usuario pregunta por casos existentes, usa search_existing_cases o list_cases_by_feature.

Responde siempre en español."""


def _call_model(messages: list) -> object:
    """Llama al modelo configurado via litellm."""
    kwargs = dict(
        model=AI_MODEL,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
        max_tokens=8096,
        api_key=AI_API_KEY or None,
    )
    if AI_BASE_URL:
        kwargs["api_base"] = AI_BASE_URL
    return litellm.completion(**kwargs)


def _dispatch_tool(tool_name: str, tool_input: dict,
                   generated_cases: list) -> tuple[dict, bool, dict, dict]:
    """
    Ejecuta la tool indicada.
    Retorna (tool_result, excel_ready, xray_result, zephyr_result).
    """
    excel_ready = False
    xray_result = None
    zephyr_result = None

    if tool_name == "generate_test_cases":
        feature = tool_input["feature"]
        cases = [TestCase(feature=feature, **c) for c in tool_input["test_cases"]]
        generated_cases.extend(cases)
        storage.save_test_cases(cases)
        tool_result = {
            "saved": len(cases),
            "ids": [c.id for c in cases],
            "message": f"Se guardaron {len(cases)} casos para '{feature}'.",
        }

    elif tool_name == "search_existing_cases":
        results = storage.search_test_cases(tool_input["query"])
        tool_result = {"count": len(results), "cases": results[:10]}

    elif tool_name == "list_cases_by_feature":
        results = storage.get_test_cases(feature=tool_input["feature"])
        tool_result = {"count": len(results), "cases": results}

    elif tool_name == "export_to_excel":
        feature = tool_input.get("feature")
        cases = storage.get_test_cases(feature=feature, limit=1000)
        if cases:
            generate_excel(cases)
            excel_ready = True
            tool_result = {
                "ready": True,
                "count": len(cases),
                "download_url": f"/api/export/excel{('?feature=' + feature) if feature else ''}",
                "message": f"Excel listo con {len(cases)} casos.",
            }
        else:
            tool_result = {"ready": False, "message": "No hay casos para exportar."}

    elif tool_name == "sync_to_xray":
        feature = tool_input.get("feature")
        cases = storage.get_test_cases(feature=feature, limit=1000)
        try:
            xray_result = push_to_xray(cases)
            tool_result = {
                "created": xray_result["created"],
                "keys": xray_result["keys"],
                "errors": len(xray_result["errors"]),
            }
        except Exception as e:
            xray_result = {"error": str(e)}
            tool_result = {"error": str(e)}

    elif tool_name == "sync_to_zephyr":
        feature = tool_input.get("feature")
        cases = storage.get_test_cases(feature=feature, limit=1000)
        try:
            zephyr_result = push_to_zephyr(cases)
            tool_result = {
                "created": zephyr_result["created"],
                "keys": zephyr_result["keys"],
                "errors": len(zephyr_result["errors"]),
            }
        except Exception as e:
            zephyr_result = {"error": str(e)}
            tool_result = {"error": str(e)}

    else:
        tool_result = {"error": f"Tool '{tool_name}' desconocida."}

    return tool_result, excel_ready, xray_result, zephyr_result


def run_agent(user_message: str, history: list = None) -> dict:
    """
    Ejecuta el agente con el mensaje del usuario.
    Retorna: { "response", "test_cases", "saved", "excel_ready", "xray", "zephyr" }
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history or [])
    messages.append({"role": "user", "content": user_message})

    generated_cases = []
    final_text = ""
    excel_ready = False
    xray_result = None
    zephyr_result = None

    while True:
        response = _call_model(messages)
        choice = response.choices[0]
        msg = choice.message

        # Acumula texto
        if msg.content:
            final_text += msg.content

        # Sin tool calls → terminado
        if not msg.tool_calls:
            break

        # Añade el turno del asistente al historial
        messages.append(msg)

        # Procesa cada tool call
        for tc in msg.tool_calls:
            tool_name = tc.function.name
            tool_input = json.loads(tc.function.arguments)

            result, _excel, _xray, _zephyr = _dispatch_tool(
                tool_name, tool_input, generated_cases
            )

            if _excel:
                excel_ready = True
            if _xray is not None:
                xray_result = _xray
            if _zephyr is not None:
                zephyr_result = _zephyr

            # Devuelve el resultado de la tool al modelo
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result),
            })

    saved_count = sum(
        1 for _ in generated_cases
    )

    return {
        "response": final_text,
        "test_cases": [tc.to_dict() for tc in generated_cases],
        "saved": saved_count,
        "excel_ready": excel_ready,
        "xray": xray_result,
        "zephyr": zephyr_result,
    }
