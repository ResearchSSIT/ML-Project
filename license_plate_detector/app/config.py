"""
config.py — Central configuration for the Parking Management System.

Edit this file to:
  - Add / remove authorized plates
  - Point to a custom YOLO model
  - Change the output directory
"""

import os
from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────────────────────

# Root of the project (one level up from this file)
BASE_DIR = Path(__file__).resolve().parent.parent

# Path to your YOLO .pt weights file.
# Default is "best.pt" in the models/ folder.
# Swap to your own custom model if needed.
MODEL_PATH = str(BASE_DIR / "models" / "best.pt")

# Where annotated videos and CSV logs will be saved
OUTPUT_DIR = str(BASE_DIR / "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Where uploaded videos are stored (used by the API)
UPLOAD_DIR = str(BASE_DIR / "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ── Authorized plates ─────────────────────────────────────────────────────────
# Add any plate number you want to allow.
# Matching is case-insensitive and ignores spaces.

AUTHORIZED_PLATES = {
    "ABC1234",
    "XYZ5678",
    "KA02MM9091",
    "KA03MN2020",
    "TN09CD1111",
    # ← Add your own plates here
}


# ── Server settings ───────────────────────────────────────────────────────────

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))
