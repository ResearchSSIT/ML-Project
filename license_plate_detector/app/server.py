"""
server.py — FastAPI backend for the Parking Management System.

Endpoints:
  GET  /           → HTML web UI
  POST /process    → Run pipeline on an uploaded video, return JSON results
  GET  /health     → Liveness check
"""

import shutil
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse

from app.config import UPLOAD_DIR, AUTHORIZED_PLATES
from app.pipeline import process_video
from app.ui import HTML_PAGE

app = FastAPI(title="Parking Management System", version="1.0")


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    """Serve the web interface."""
    return HTML_PAGE


@app.get("/health")
async def health():
    """Quick liveness check."""
    return {"status": "ok", "authorized_plates": len(AUTHORIZED_PLATES)}


@app.post("/process")
async def process_endpoint(
    file: UploadFile = File(...),
    conf: float = Form(0.3),
):
    """
    Accept a video upload, run the full YOLO + OCR pipeline, return JSON results.

    Form fields:
      file  — the video file (.mp4, .avi, .mov, …)
      conf  — YOLO confidence threshold (default 0.3)
    """
    # Save the uploaded file to disk
    save_path = str(Path(UPLOAD_DIR) / file.filename)
    try:
        with open(save_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not save file: {e}")

    # Run pipeline
    try:
        result = process_video(video_path=save_path, conf=conf)
        return JSONResponse(result)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
