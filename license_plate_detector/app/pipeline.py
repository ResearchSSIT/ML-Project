"""
pipeline.py — Core detection pipeline
Reads a video, detects & tracks license plates with YOLO + BotSORT,
reads plate text with EasyOCR, and checks against the authorized list.
"""

import cv2
import numpy as np
import easyocr
import base64
import os
import time
import pandas as pd
import torch
from pathlib import Path
from collections import defaultdict
from ultralytics import YOLO

from app.config import MODEL_PATH, AUTHORIZED_PLATES, OUTPUT_DIR


# ── Load models once at import time ──────────────────────────────────────────
print(f"[INFO] Loading YOLO model from: {MODEL_PATH}")
model = YOLO(MODEL_PATH)
print("✅ YOLO loaded")

USE_GPU = torch.cuda.is_available()
print(f"[INFO] GPU available: {USE_GPU}")
print("[INFO] Loading EasyOCR (first run may take ~30s to download models)...")
reader = easyocr.Reader(["en"], gpu=USE_GPU)
print("✅ EasyOCR ready")


# ── Helper functions ──────────────────────────────────────────────────────────

def is_authorized(plate_text: str) -> bool:
    """Return True if plate_text matches any entry in AUTHORIZED_PLATES."""
    cleaned = plate_text.upper().replace(" ", "")
    return any(cleaned == p.upper().replace(" ", "") for p in AUTHORIZED_PLATES)


def bgr_to_b64(img: np.ndarray) -> str:
    """Encode a BGR image as a base64 JPEG string (for sending to the browser)."""
    _, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 80])
    return base64.b64encode(buf).decode()


def enhance_crop(crop_bgr: np.ndarray) -> np.ndarray:
    """
    Upscale + CLAHE contrast enhancement on a plate crop.
    Better contrast → better OCR accuracy.
    """
    h, w = crop_bgr.shape[:2]
    scale = max(1, 120 // max(h, 1))
    big   = cv2.resize(crop_bgr, (w * scale, h * scale), interpolation=cv2.INTER_CUBIC)
    gray  = cv2.cvtColor(big, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    return clahe.apply(gray)


def run_ocr(crop_bgr: np.ndarray) -> tuple[str, float]:
    """Return (plate_text, confidence) for a single plate crop image."""
    enhanced = enhance_crop(crop_bgr)
    hits = reader.readtext(enhanced, detail=1, paragraph=False)
    best_text, best_conf = "", 0.0
    for (_, text, prob) in hits:
        if prob > best_conf:
            best_text = text.strip().upper()
            best_conf = prob
    cleaned = "".join(c for c in best_text if c.isalnum()).strip()
    return cleaned or "???", round(best_conf, 3)


# ── Main pipeline ─────────────────────────────────────────────────────────────

def process_video(
    video_path: str,
    conf: float = 0.3,
    ocr_every: int = 5,
) -> dict:
    """
    Full detection pipeline on a local video file.

    Parameters
    ----------
    video_path : str
        Absolute or relative path to the input video.
    conf : float
        YOLO detection confidence threshold (0.0 – 1.0).
    ocr_every : int
        Run OCR once every N frames per tracked object (throttle for speed).

    Returns
    -------
    dict with keys:
        output_video  — path to the annotated .mp4
        csv_path      — path to the per-frame results CSV
        detections    — list of per-track summary dicts
        total_frames  — number of frames processed
        elapsed_sec   — wall-clock seconds
    """
    if not os.path.isfile(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    src_fps      = cap.get(cv2.CAP_PROP_FPS) or 30
    w            = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h            = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    stem         = Path(video_path).stem
    out_mp4      = str(Path(OUTPUT_DIR) / f"{stem}_annotated.mp4")
    out_csv      = str(Path(OUTPUT_DIR) / f"{stem}_results.csv")

    writer = cv2.VideoWriter(
        out_mp4,
        cv2.VideoWriter_fourcc(*"mp4v"),
        src_fps,
        (w, h),
    )

    # Per-track state
    ocr_cache      : dict[int, str]         = {}
    ocr_conf_cache : dict[int, float]       = {}
    frame_hits     : dict[int, int]         = defaultdict(int)
    first_frame    : dict[int, np.ndarray]  = {}
    log_rows       = []
    t0             = time.time()
    frame_idx      = 0

    print(f"[INFO] Processing {total_frames} frames at {src_fps:.1f} fps ...")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # YOLO + BotSORT tracking
        results = model.track(
            frame,
            persist=True,
            tracker="botsort.yaml",
            conf=conf,
            verbose=False,
        )

        if results and results[0].boxes is not None:
            for box in results[0].boxes:
                if box.id is None:
                    continue

                track_id  = int(box.id.item())
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                yolo_conf = round(float(box.conf[0].item()), 3)

                if x2 <= x1 or y2 <= y1:
                    continue

                crop = frame[y1:y2, x1:x2]

                # OCR (throttled per track)
                frame_hits[track_id] += 1
                if frame_hits[track_id] % ocr_every == 1 or track_id not in ocr_cache:
                    text, oconf = run_ocr(crop)
                    ocr_cache[track_id]      = text
                    ocr_conf_cache[track_id] = oconf
                else:
                    text  = ocr_cache[track_id]
                    oconf = ocr_conf_cache[track_id]

                # Save first good crop per track for the UI thumbnail
                if track_id not in first_frame and text != "???":
                    first_frame[track_id] = crop.copy()

                # Draw bounding box + label (green = authorized, red = unauthorized)
                auth  = is_authorized(text)
                color = (0, 200, 0) if auth else (0, 0, 220)
                label = f"ID:{track_id} {text} ({'AUTH' if auth else 'UNAUTH'})"

                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                ly = max(y1 - 6, th + 4)
                cv2.rectangle(frame, (x1, ly - th - 4), (x1 + tw + 4, ly + 2), color, cv2.FILLED)
                cv2.putText(frame, label, (x1 + 2, ly),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

                log_rows.append({
                    "frame": frame_idx, "track_id": track_id,
                    "plate": text, "ocr_conf": oconf, "yolo_conf": yolo_conf,
                    "authorized": auth, "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                })

        writer.write(frame)
        frame_idx += 1

        if frame_idx % 50 == 0:
            pct = frame_idx / max(total_frames, 1) * 100
            print(f"  {frame_idx}/{total_frames}  ({pct:.0f}%)")

    cap.release()
    writer.release()

    # Save per-frame CSV log
    df = pd.DataFrame(log_rows)
    if not df.empty:
        df.to_csv(out_csv, index=False)

    # Build per-track summary (best plate = most-frequent non-??? reading)
    summary = []
    if not df.empty:
        for tid, grp in df.groupby("track_id"):
            valid = grp[grp["plate"] != "???"]
            if valid.empty:
                plate = "???"
                oconf = 0.0
            else:
                plate = valid["plate"].mode().iloc[0]
                oconf = round(valid["ocr_conf"].max(), 3)
            auth     = is_authorized(plate)
            crop_b64 = bgr_to_b64(first_frame[tid]) if tid in first_frame else ""
            summary.append({
                "track_id":    int(tid),
                "plate":       plate,
                "ocr_conf":    oconf,
                "authorized":  auth,
                "crop_b64":    crop_b64,
                "frames_seen": int(len(grp)),
            })

    elapsed = round(time.time() - t0, 1)
    print(f"\n✅ Done in {elapsed}s | {len(summary)} unique plates | saved → {out_mp4}")

    return {
        "output_video": out_mp4,
        "csv_path":     out_csv if not df.empty else None,
        "detections":   summary,
        "total_frames": frame_idx,
        "elapsed_sec":  elapsed,
    }
