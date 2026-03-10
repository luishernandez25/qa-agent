import os
from dotenv import load_dotenv

load_dotenv()

# ── AI Model (cualquier proveedor compatible con litellm) ────────────────────
# Ejemplos de AI_MODEL:
#   claude-sonnet-4-6          → Anthropic
#   gpt-4o                     → OpenAI
#   gemini/gemini-2.0-flash    → Google
#   groq/llama-3.3-70b-versatile → Groq
#   mistral/mistral-large-latest → Mistral
#   ollama/llama3              → Ollama (local)
#   openrouter/anthropic/claude-3.5-sonnet → OpenRouter
AI_API_KEY  = os.getenv("AI_API_KEY", "")
AI_MODEL    = os.getenv("AI_MODEL", "claude-sonnet-4-6")
AI_BASE_URL = os.getenv("AI_BASE_URL", "")   # opcional: endpoint personalizado

STORAGE_MODE = os.getenv("STORAGE_MODE", "local")  # "local" or "databricks"

# Databricks
DATABRICKS_SERVER_HOSTNAME = os.getenv("DATABRICKS_SERVER_HOSTNAME", "")
DATABRICKS_HTTP_PATH = os.getenv("DATABRICKS_HTTP_PATH", "")
DATABRICKS_ACCESS_TOKEN = os.getenv("DATABRICKS_ACCESS_TOKEN", "")
DATABRICKS_CATALOG = os.getenv("DATABRICKS_CATALOG", "main")
DATABRICKS_SCHEMA = os.getenv("DATABRICKS_SCHEMA", "agentqa")

# Local storage path
LOCAL_DELTA_PATH = "./data/test_cases"
LOCAL_DB_PATH = "./data/agentqa.duckdb"

# Xray Cloud
XRAY_CLIENT_ID     = os.getenv("XRAY_CLIENT_ID", "")
XRAY_CLIENT_SECRET = os.getenv("XRAY_CLIENT_SECRET", "")
XRAY_BASE_URL      = os.getenv("XRAY_BASE_URL", "https://xray.cloud.getxray.app/api/v2")

# Zephyr Scale Cloud
ZEPHYR_API_TOKEN   = os.getenv("ZEPHYR_API_TOKEN", "")
ZEPHYR_BASE_URL    = os.getenv("ZEPHYR_BASE_URL", "https://api.zephyrscale.smartbear.com/v2")

# Jira (compartido por Xray y Zephyr)
JIRA_PROJECT_KEY   = os.getenv("JIRA_PROJECT_KEY", "")
