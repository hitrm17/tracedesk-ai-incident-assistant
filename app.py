"""Local, stateless API for the TraceDesk incident lookup."""
from pathlib import Path
from typing import Literal

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field

import engine

ROOT = Path(__file__).parent
app = FastAPI(title="TraceDesk", version="1.0.0")


class Query(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    query: str = Field(min_length=2, max_length=2000, description="Redacted error or symptom")
    area: Literal["All", "SQLite", "JSON", "Text", "CSV", "Python"] = "All"
    use_model: bool = False


@app.middleware("http")
async def limit(request: Request, call_next):
    if request.method == "POST":
        size = request.headers.get("content-length", "")
        if not size.isdecimal() or len(size) > 6 or int(size) > 64000:
            return JSONResponse({"error": "Use a short text sample."}, 413)
        if request.headers.get("content-type", "").split(";")[0] != "application/json":
            return JSONResponse({"error": "Expected JSON"}, 415)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(ROOT / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/benchmark")
def benchmark():
    return FileResponse(ROOT / "results.json")


@app.get("/guides")
def guides():
    return engine.GUIDES


@app.post("/search")
def search(data: Query):
    """Return ranked evidence and a single recommendation only when the gates pass."""
    return engine.search(data.query, data.area, data.use_model)


if __name__ == "__main__":
    import sys
    import threading
    import webbrowser

    if "--open" in sys.argv:
        threading.Timer(1.3, lambda: webbrowser.open("http://127.0.0.1:8012")).start()
    uvicorn.run(app, host="127.0.0.1", port=8012, access_log=False)
