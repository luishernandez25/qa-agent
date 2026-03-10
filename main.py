from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel
from typing import Optional
import io
import storage
from agent.agent import run_agent
from export.excel import generate_excel
from integrations.xray import push_to_xray
from integrations.zephyr import push_to_zephyr

app = FastAPI(title="AgentQA", description="Agente generador de casos de prueba")


# ── Request/Response models ──────────────────────────────────────────────────

class GenerateRequest(BaseModel):
    message: str
    history: Optional[list] = None

class SearchRequest(BaseModel):
    query: str

class FeatureRequest(BaseModel):
    feature: str

class SyncRequest(BaseModel):
    feature: Optional[str] = None
    ids: Optional[list] = None  # si se quiere sincronizar solo algunos IDs


# ── API Routes ───────────────────────────────────────────────────────────────

@app.post("/api/generate")
async def generate(req: GenerateRequest):
    try:
        result = run_agent(req.message, req.history or [])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/cases")
async def list_cases(feature: Optional[str] = None, limit: int = 50):
    try:
        cases = storage.get_test_cases(feature=feature, limit=limit)
        return {"count": len(cases), "cases": cases}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/search")
async def search(q: str, limit: int = 20):
    try:
        cases = storage.search_test_cases(query=q, limit=limit)
        return {"count": len(cases), "cases": cases}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Export ───────────────────────────────────────────────────────────────────

@app.get("/api/export/excel")
async def export_excel(feature: Optional[str] = None):
    try:
        cases = storage.get_test_cases(feature=feature, limit=5000)
        if not cases:
            raise HTTPException(status_code=404, detail="No hay casos de prueba para exportar.")
        excel_bytes = generate_excel(cases)
        filename = f"test_cases{'_' + feature if feature else ''}.xlsx"
        return StreamingResponse(
            io.BytesIO(excel_bytes),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Integrations ──────────────────────────────────────────────────────────────

@app.post("/api/sync/xray")
async def sync_xray(req: SyncRequest):
    try:
        cases = storage.get_test_cases(feature=req.feature, limit=1000)
        if not cases:
            raise HTTPException(status_code=404, detail="No hay casos para sincronizar.")
        result = push_to_xray(cases)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/sync/zephyr")
async def sync_zephyr(req: SyncRequest):
    try:
        cases = storage.get_test_cases(feature=req.feature, limit=1000)
        if not cases:
            raise HTTPException(status_code=404, detail="No hay casos para sincronizar.")
        result = push_to_zephyr(cases)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Frontend ─────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index():
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return f.read()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
