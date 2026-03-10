# AgentQA

Agente de inteligencia artificial para **generar, almacenar y sincronizar casos de prueba** de forma automática.

- Genera casos funcionales, edge cases, negativos y de performance a partir de una descripción en lenguaje natural
- Almacena los casos en local (DuckDB) o en Databricks (Delta Lake)
- Exporta a Excel formateado con hojas por feature, colores y filtros
- Sincroniza directamente con **Jira Xray Cloud** o **Zephyr Scale Cloud**

---

## Requisitos previos

| Herramienta | Versión mínima |
|---|---|
| Python | 3.11+ |
| pip | cualquiera reciente |

Necesitarás al menos una API key de Anthropic para que el agente funcione. El resto de integraciones son opcionales.

---

## Instalación

### 1. Clona o descarga el proyecto

```bash
git clone <url-del-repo>
cd AgentQA
```

### 2. Crea un entorno virtual (recomendado)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Instala las dependencias

```bash
pip install -r requirements.txt
```

---

## Configuración

### 1. Crea el archivo `.env`

Copia el archivo de ejemplo:

```bash
cp .env.example .env
```

### 2. Configura las variables obligatorias

Abre `.env` y rellena al menos la API key y el modelo:

```env
AI_API_KEY=tu_api_key_aqui
AI_MODEL=claude-sonnet-4-6
```

El sistema es compatible con cualquier proveedor. Solo cambia `AI_MODEL` y `AI_API_KEY`:

| Proveedor | `AI_MODEL` | Dónde obtener la key |
|---|---|---|
| **Anthropic** | `claude-sonnet-4-6` | console.anthropic.com/settings/api-keys |
| **OpenAI** | `gpt-4o` | platform.openai.com/api-keys |
| **Google Gemini** | `gemini/gemini-2.0-flash` | aistudio.google.com/app/apikey |
| **Groq** *(gratis)* | `groq/llama-3.3-70b-versatile` | console.groq.com/keys |
| **Mistral** | `mistral/mistral-large-latest` | console.mistral.ai/api-keys |
| **OpenRouter** | `openrouter/anthropic/claude-3.5-sonnet` | openrouter.ai/keys |
| **Ollama** *(local)* | `ollama/llama3` | Sin key — añade `AI_BASE_URL=http://localhost:11434` |

---

## Arrancar la aplicación

```bash
python main.py
```

Abre el navegador en:

```
http://localhost:8000
```

---

## Uso de la interfaz

La pantalla está dividida en dos paneles:

```
┌─────────────────────┬──────────────────────────┐
│      Chat           │    Casos de Prueba        │
│                     │                           │
│  Escribe aquí lo    │  Buscador + filtros        │
│  que quieres        │  Botones: Excel / Xray /  │
│  testear            │  Zephyr                   │
│                     │  Lista de casos           │
└─────────────────────┴──────────────────────────┘
```

### Generar casos de prueba

Escribe en el chat una descripción de la funcionalidad:

> "Genera casos de prueba para el login con usuario y contraseña"

> "Necesito casos para el endpoint POST /api/orders que valida stock"

> "Crea casos para el flujo de checkout de un e-commerce"

El agente generará automáticamente casos de tipo:
- **functional** — happy path, flujo principal
- **edge_case** — valores límite, casos borde
- **negative** — entradas inválidas, errores esperados
- **performance** — carga, tiempo de respuesta

Los casos se guardan automáticamente y aparecen en el panel derecho.

### Buscar casos existentes

Puedes preguntar al agente:

> "Busca los casos de login que ya tenemos"

> "Muéstrame todos los casos del módulo de pagos"

O usar el buscador del panel derecho para filtrar por keyword, feature o tag.

### Ver detalle de un caso

Haz clic sobre cualquier tarjeta del panel derecho para expandirla y ver:
- Precondiciones
- Pasos numerados
- Resultado esperado

---

## Exportar a Excel

Haz clic en el botón **⬇ Excel** en la barra de acciones.

- Si tienes un filtro activo en el buscador, exporta solo los casos de esa feature
- Si no hay filtro, exporta todos los casos

El archivo `.xlsx` descargado contiene:

| Hoja | Contenido |
|---|---|
| **Resumen** | Estadísticas por tipo, prioridad y feature |
| **Casos de Prueba** | Todos los casos con filtros y colores |
| **[Feature]** | Una hoja por cada feature encontrada |

---

## Integración con Jira Xray Cloud

### Configuración

1. Accede a tu workspace de Xray: https://www.getxray.app/
2. Ve a **Settings → API Keys** y crea un par de credenciales (Client ID + Client Secret)
3. Anota la clave de tu proyecto Jira (ej. `MYPROJ`)
4. Añade al `.env`:

```env
JIRA_PROJECT_KEY=MYPROJ
XRAY_CLIENT_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
XRAY_CLIENT_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### Sincronizar

Haz clic en **↑ Jira Xray** en la barra de acciones.

- El agente crea un **Test Issue** en Jira por cada caso de prueba
- Los pasos, prioridad, labels y descripción se mapean automáticamente
- Si hay un filtro activo, sincroniza solo los casos de esa feature

También puedes pedírselo al agente directamente:

> "Sincroniza los casos de login con Xray"

---

## Integración con Zephyr Scale Cloud

### Configuración

1. Accede a tu instancia de Zephyr Scale: https://smartbear.com/test-management/zephyr-scale/
2. Ve a **Settings → API Access Tokens** y genera un token
3. Anota la clave de tu proyecto Jira (ej. `MYPROJ`)
4. Añade al `.env`:

```env
JIRA_PROJECT_KEY=MYPROJ
ZEPHYR_API_TOKEN=eyJhbGciOiJIUzI1NiJ9...
```

### Sincronizar

Haz clic en **↑ Zephyr Scale** en la barra de acciones.

- El agente crea un **Test Case** en Zephyr por cada caso
- Los pasos, precondiciones, prioridad y labels se mapean automáticamente

---

## Almacenamiento en Databricks (opcional)

Por defecto los casos se guardan en local con DuckDB (`./data/agentqa.duckdb`). Para usar Databricks:

### 1. Crea una cuenta Free Edition

Regístrate en: https://www.databricks.com/learn/free-edition

> La Free Edition es perpetua (sin límite de tiempo) para uso no comercial. Incluye serverless compute y Unity Catalog.

### 2. Obtén las credenciales

Dentro de tu workspace de Databricks:

1. Ve a **SQL Warehouses** → selecciona o crea uno → **Connection details**
2. Copia el **Server Hostname** y el **HTTP Path**
3. Ve a tu perfil → **Settings → Developer → Access Tokens** → **Generate token**

### 3. Configura el `.env`

```env
STORAGE_MODE=databricks
DATABRICKS_SERVER_HOSTNAME=adb-xxxxxxxxxxxx.xx.azuredatabricks.net
DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/xxxxxxxxxxxxxxxx
DATABRICKS_ACCESS_TOKEN=dapi...
DATABRICKS_CATALOG=main
DATABRICKS_SCHEMA=agentqa
```

La tabla Delta se crea automáticamente en `main.agentqa.test_cases` la primera vez que se guarda un caso.

---

## Estructura del proyecto

```
AgentQA/
├── agent/
│   ├── agent.py          # Loop del agente (Claude API + tool use)
│   └── tools.py          # Definición de las 6 herramientas del agente
├── export/
│   └── excel.py          # Generación de Excel con openpyxl
├── integrations/
│   ├── xray.py           # Cliente Jira Xray Cloud v2
│   └── zephyr.py         # Cliente Zephyr Scale Cloud
├── models/
│   └── test_case.py      # Schema Pydantic de un caso de prueba
├── storage/
│   ├── local.py          # DuckDB (almacenamiento local)
│   └── databricks.py     # Databricks SQL Connector
├── templates/
│   └── index.html        # Interfaz web (chat + panel de casos)
├── config.py             # Carga de variables de entorno
├── main.py               # FastAPI: endpoints y servidor
├── requirements.txt
├── .env                  # Variables de entorno (no subir a git)
└── .env.example          # Plantilla de configuración
```

---

## Variables de entorno — referencia completa

| Variable | Obligatoria | Descripción |
|---|---|---|
| `AI_API_KEY` | Sí | API key del proveedor elegido |
| `AI_MODEL` | No (default: `claude-sonnet-4-6`) | Nombre del modelo (ver tabla de proveedores) |
| `AI_BASE_URL` | No | URL personalizada (Ollama, Azure, etc.) |
| `STORAGE_MODE` | No (default: `local`) | `local` o `databricks` |
| `DATABRICKS_SERVER_HOSTNAME` | Solo si Databricks | Hostname del workspace |
| `DATABRICKS_HTTP_PATH` | Solo si Databricks | HTTP path del SQL Warehouse |
| `DATABRICKS_ACCESS_TOKEN` | Solo si Databricks | Token de acceso |
| `DATABRICKS_CATALOG` | No (default: `main`) | Catálogo Unity Catalog |
| `DATABRICKS_SCHEMA` | No (default: `agentqa`) | Schema dentro del catálogo |
| `JIRA_PROJECT_KEY` | Solo si Xray o Zephyr | Clave del proyecto Jira |
| `XRAY_CLIENT_ID` | Solo si Xray | Client ID de Xray Cloud |
| `XRAY_CLIENT_SECRET` | Solo si Xray | Client Secret de Xray Cloud |
| `XRAY_BASE_URL` | No | URL base de Xray (default incluido) |
| `ZEPHYR_API_TOKEN` | Solo si Zephyr | Token de Zephyr Scale Cloud |
| `ZEPHYR_BASE_URL` | No | URL base de Zephyr (default incluido) |

---

## API REST

La aplicación expone los siguientes endpoints:

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/generate` | Ejecuta el agente con un mensaje |
| `GET` | `/api/cases` | Lista casos (`?feature=Login&limit=50`) |
| `GET` | `/api/search` | Busca casos (`?q=login`) |
| `GET` | `/api/export/excel` | Descarga Excel (`?feature=Login`) |
| `POST` | `/api/sync/xray` | Sincroniza con Jira Xray |
| `POST` | `/api/sync/zephyr` | Sincroniza con Zephyr Scale |

Documentación interactiva disponible en: `http://localhost:8000/docs`
