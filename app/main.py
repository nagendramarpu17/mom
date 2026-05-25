"""MOM Generator - Minutes of Meeting from audio or transcript files."""

from __future__ import annotations

import os
import sys
import webbrowser
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import load_environment, project_root
from app.routes import router

load_environment()

app = FastAPI(
    title="MOM Generator",
    description="Generate structured Minutes of Meeting from audio or transcript files.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

static_dir = project_root() / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
app.include_router(router, prefix="/api")


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(static_dir / "index.html")


@app.get("/health")
async def health():
    import os

    load_environment()
    return {
        "status": "ok",
        "api_key_configured": bool((os.getenv("OPENAI_API_KEY") or "").strip()),
    }


def run_server(open_browser: bool = True) -> None:
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8765"))
    url = f"http://{host}:{port}"

    if open_browser:
        webbrowser.open(url)

    import uvicorn

    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    run_server()
