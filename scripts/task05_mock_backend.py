"""Mock backend для smoke-теста desktop (TASK-05), без вызовов модели."""
from __future__ import annotations

import json
from pathlib import Path

import uvicorn
from fastapi import FastAPI, File, UploadFile

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "docs" / "task_reports" / "fixtures" / "TASK_03_5_4_ui_fixtures.json"

app = FastAPI(title="Mock backend TASK-05")
_data = json.loads(FIXTURES.read_text(encoding="utf-8"))


@app.get("/health")
def health():
    return {"status": "healthy", "service": "mock", "prompts_version": "1.1"}


@app.post("/analyze_text")
def analyze_text(payload: dict):
    return {"success": True, "analysis": _data["text_analysis"], "error": None}


@app.post("/analyze_image")
async def analyze_image(file: UploadFile = File(...)):
    await file.read()
    return {"success": True, "analysis": _data["image_analysis"], "error": None}


@app.post("/parse_demo")
def parse_demo(payload: dict):
    return {
        "success": True,
        "data": {
            "url": payload.get("url", ""),
            "title": "Mock",
            "h1": "Mock",
            "first_paragraph": "Mock paragraph for desktop smoke test.",
            "analysis": _data["image_analysis"],
        },
        "error": None,
    }


@app.get("/history")
def history():
    return {
        "items": [
            {
                "id": "mock-1",
                "timestamp": "2026-12-17T12:00:00",
                "request_type": "text",
                "request_summary": "Smoke mock text",
                "response_summary": "Mock summary",
            }
        ],
        "total": 1,
    }


@app.delete("/history")
def clear_history():
    return {"success": True, "message": "ok"}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8010, log_level="warning")