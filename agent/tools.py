"""
Tool definitions en formato OpenAI function-calling (estándar soportado por litellm
y compatible con Anthropic, OpenAI, Gemini, Groq, Mistral, etc.)
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "generate_test_cases",
            "description": (
                "Genera casos de prueba estructurados para una funcionalidad o escenario dado. "
                "Incluye casos funcionales, edge cases, casos negativos y de error."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "feature": {
                        "type": "string",
                        "description": "Nombre de la funcionalidad o módulo (e.g. 'Login', 'Checkout', 'API /users')"
                    },
                    "test_cases": {
                        "type": "array",
                        "description": "Lista de casos de prueba generados",
                        "items": {
                            "type": "object",
                            "properties": {
                                "title":           {"type": "string", "description": "Título corto del caso"},
                                "description":     {"type": "string", "description": "Descripción del objetivo del caso"},
                                "type":            {"type": "string", "enum": ["functional", "edge_case", "negative", "performance"]},
                                "priority":        {"type": "string", "enum": ["high", "medium", "low"]},
                                "preconditions":   {"type": "string", "description": "Condiciones previas necesarias"},
                                "steps":           {"type": "string", "description": "Pasos a seguir (numerados)"},
                                "expected_result": {"type": "string", "description": "Resultado esperado"},
                                "tags":            {"type": "string", "description": "Tags separados por coma"}
                            },
                            "required": ["title", "description", "type", "priority",
                                         "preconditions", "steps", "expected_result", "tags"]
                        }
                    }
                },
                "required": ["feature", "test_cases"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_existing_cases",
            "description": "Busca casos de prueba ya almacenados por feature, keyword o tag.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Término de búsqueda"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_cases_by_feature",
            "description": "Lista todos los casos de prueba de una funcionalidad específica.",
            "parameters": {
                "type": "object",
                "properties": {
                    "feature": {"type": "string", "description": "Nombre de la funcionalidad"}
                },
                "required": ["feature"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "export_to_excel",
            "description": (
                "Exporta casos de prueba a un archivo Excel (.xlsx) formateado. "
                "Úsalo cuando el usuario pida exportar o descargar los casos."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "feature": {"type": "string", "description": "Si se indica, exporta solo esa feature. Si no, exporta todos."}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "sync_to_xray",
            "description": (
                "Envía casos de prueba a Jira Xray Cloud. "
                "Úsalo cuando el usuario pida sincronizar con Xray o Jira."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "feature": {"type": "string", "description": "Si se indica, sincroniza solo esa feature. Si no, todos."}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "sync_to_zephyr",
            "description": (
                "Envía casos de prueba a Zephyr Scale Cloud. "
                "Úsalo cuando el usuario pida sincronizar con Zephyr."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "feature": {"type": "string", "description": "Si se indica, sincroniza solo esa feature. Si no, todos."}
                },
                "required": []
            }
        }
    }
]
