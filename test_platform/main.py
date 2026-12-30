"""轻量测试管理平台：用例库与执行结果看板。"""
import os

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = FastAPI(title="Test Platform")
db.init_db()


class ImportPayload(BaseModel):
    project: str = "api_auto_framework"
    batch: str = Field(default_factory=lambda: "manual")
    results: list[dict]


@app.get("/")
def index():
    return FileResponse(os.path.join(BASE_DIR, "web", "index.html"))


@app.get("/api/summary")
def summary():
    return db.get_summary()


@app.get("/api/runs")
def runs(project: str = "", status: str = "", limit: int = 50):
    return db.get_runs(project=project, status=status, limit=limit)


@app.get("/api/cases")
def cases(limit: int = 100):
    return db.get_cases(limit=limit)


@app.post("/api/runs/import")
def import_runs(payload: ImportPayload):
    if not payload.results:
        raise HTTPException(status_code=400, detail="results 不能为空")
    count = db.insert_results(payload.results, payload.project, payload.batch)
    return {"imported": count, "project": payload.project, "batch": payload.batch}


app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "web")), name="static")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("PLATFORM_PORT", "8100")))
