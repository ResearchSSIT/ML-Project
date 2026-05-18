# 🚗 License Plate Detector & Parking Management System

Detect license plates in a video, read the plate text with OCR, and automatically mark each vehicle as **✅ Authorized** or **🚫 Unauthorized** — all through a clean browser UI.

**Tech stack:** YOLOv8 · BotSORT Tracking · EasyOCR · FastAPI · Python

---

## Table of Contents

1. [How It Works](#how-it-works)
2. [Option A — Run on Google Colab (easiest, no setup)](#option-a--run-on-google-colab)
3. [Option B — Run Locally on Your Machine](#option-b--run-locally-on-your-machine)
4. [Folder Structure](#folder-structure)
5. [Customization](#customization)
6. [Troubleshooting](#troubleshooting)

---

## How It Works

```
Your video
    │
    ▼
YOLOv8 detects plate bounding boxes each frame
    │
    ▼
BotSORT assigns a consistent ID to each plate across frames
    │
    ▼
CLAHE image enhancement → EasyOCR reads the plate text
    │
    ▼
Text checked against your AUTHORIZED_PLATES list
    │
    ▼
Annotated video saved + results shown in browser UI
```

---

## Option A — Run on Google Colab

> **Best for:** Trying the project quickly with no installation. Google gives you a free GPU.

### Step 1 — Open the notebook

1. Go to [Google Colab](https://colab.research.google.com)
2. Click **File → Upload notebook**
3. Upload the file `License_Plate_Detector___Parking_Management_System.ipynb`

### Step 2 — Enable GPU (important for speed)

> Runtime → Change runtime type → **T4 GPU** → Save

### Step 3 — Get a free ngrok token

ngrok gives your Colab notebook a public URL so you can open the UI in your browser.

1. Go to [ngrok.com](https://ngrok.com) and create a free account
2. Go to [Your Authtoken page](https://dashboard.ngrok.com/get-started/your-authtoken)
3. Copy your token (looks like `2abc...xyz`)

### Step 4 — Add your YOLO model weights

The notebook needs a YOLO `.pt` weights file to detect license plates.

**Option 1 — Download a pre-trained model (recommended for beginners)**

Run this in a new Colab cell:

```python
# Downloads a license plate detector from Roboflow (free)
!pip install roboflow -q
from roboflow import Roboflow
rf = Roboflow(api_key="YOUR_ROBOFLOW_API_KEY")  # free at roboflow.com
project = rf.workspace().project("license-plate-recognition-rxg4e")
model = project.version(4).download("yolov8")
```

Or just use a general YOLOv8 model to test (won't be plate-specific):

```python
from ultralytics import YOLO
YOLO("yolov8n.pt")  # auto-downloads; rename to best.pt
```

**Option 2 — Upload your own `best.pt`**

In Colab's left sidebar → Files icon → Upload → select your `.pt` file.
It will be at `/content/best.pt`.

### Step 5 — Run all cells in order

Click **Runtime → Run all** (or run each cell top to bottom with `Shift+Enter`).

When you reach **Step 5**, paste your ngrok token when prompted. A URL like `https://xxxx.ngrok-free.app` will be printed.

### Step 6 — Use the UI

1. Open the printed ngrok URL in your browser
2. Upload your parking lot video via the file picker
3. Click **▶ Run Detection**
4. Results appear below — authorized plates in green, unauthorized in red

> **Output files** are saved to `/content/` inside Colab:
> - `<videoname>_annotated.mp4` — video with bounding boxes drawn
> - `<videoname>_results.csv` — one row per detection per frame

---

## Option B — Run Locally on Your Machine

> **Best for:** Running on your own computer without time limits.

### Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.10 or 3.11 | [python.org](https://python.org) |
| pip | latest | comes with Python |
| Git | any | [git-scm.com](https://git-scm.com) |
| GPU (optional) | CUDA 11.8+ | CPU works but is slower |

### Step 1 — Download the project files

```bash
# If you have git:
git clone https://github.com/yourname/license-plate-detector.git
cd license-plate-detector

# Or download the ZIP from GitHub and unzip it, then:
cd license-plate-detector
```

### Step 2 — Create a virtual environment

A virtual environment keeps this project's packages separate from your other Python projects.

```bash
# Create the environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate

# On Mac / Linux:
source venv/bin/activate
```

You should see `(venv)` at the start of your terminal prompt.

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

> ⏳ This takes 3–10 minutes the first time (downloading PyTorch, EasyOCR models, etc.)

**If you have an NVIDIA GPU**, install PyTorch with CUDA support for much faster processing:

```bash
# Replace the default torch with CUDA version (visit pytorch.org for your exact command)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Step 4 — Add your YOLO model weights

Place your `best.pt` file in the `models/` folder:

```
license-plate-detector/
└── models/
    └── best.pt   ← put it here
```

**Don't have a model yet?** Download one:

```bash
# Quick test model (general object detector, not plate-specific)
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
# Then copy the downloaded file:
# Windows: copy %USERPROFILE%\.cache\torch\hub\... models\best.pt
# Mac/Linux: cp ~/.cache/ultralytics/yolov8n.pt models/best.pt
```

For a proper plate detector, search [Roboflow Universe](https://universe.roboflow.com/search?q=license+plate+detection) and download a YOLOv8 model.

### Step 5 — Add your authorized plates

Open `app/config.py` in any text editor and add your plate numbers:

```python
AUTHORIZED_PLATES = {
    "ABC1234",
    "XYZ5678",
    "KA02MM9091",
    # ← add yours here
}
```

Save the file.

### Step 6 — Start the server

```bash
python main.py
```

You should see:

```
=======================================================
🚀  Starting Parking Management System
🌐  Open in browser: http://localhost:8000
📡  API docs:        http://localhost:8000/docs
=======================================================
[INFO] Loading YOLO model...
✅ YOLO loaded
[INFO] Loading EasyOCR...
✅ EasyOCR ready
```

> The first run downloads EasyOCR language models (~200 MB). Subsequent runs are instant.

### Step 7 — Use the web interface

1. Open [http://localhost:8000](http://localhost:8000) in your browser
2. Click the upload area and select your parking lot video
3. Adjust the confidence threshold if needed (lower = more detections, higher = fewer false positives)
4. Click **▶ Run Detection**
5. Results appear on the same page

**Output files** are saved to the `outputs/` folder:
- `<videoname>_annotated.mp4` — video with colored bounding boxes
- `<videoname>_results.csv` — spreadsheet with every detection

---

## Folder Structure

```
license-plate-detector/
│
├── main.py                  ← START HERE: runs the server
│
├── app/
│   ├── __init__.py
│   ├── config.py            ← Edit this: authorized plates, model path
│   ├── pipeline.py          ← Core detection logic (YOLO + OCR)
│   ├── server.py            ← FastAPI routes (web server)
│   └── ui.py                ← HTML web interface (single-page app)
│
├── models/
│   ├── README.txt
│   └── best.pt              ← Your YOLO weights go here (not included)
│
├── uploads/                 ← Videos you upload are stored here temporarily
│
├── outputs/                 ← Annotated videos + CSV logs saved here
│
├── requirements.txt         ← Python package list
├── .gitignore
└── README.md                ← You are here
```

---

## Customization

### Add or remove authorized plates

Edit the set in `app/config.py`:

```python
AUTHORIZED_PLATES = {
    "MH12AB1234",
    "DL01XX9999",
    # remove plates by deleting their line
}
```

Restart the server after saving.

### Use a different YOLO model

Change `MODEL_PATH` in `app/config.py`:

```python
MODEL_PATH = "/absolute/path/to/my_custom_model.pt"
```

### Change the output folder

```python
OUTPUT_DIR = "/home/user/parking_results"
```

### Tune detection speed vs accuracy

In `app/pipeline.py`, the `process_video()` function has an `ocr_every` parameter:

```python
# Run OCR once every N frames per tracked vehicle
# Lower = more accurate but slower
# Higher = faster but may miss brief plates
result = process_video(video_path, conf=0.3, ocr_every=5)
```

### Change the server port

Set the `PORT` environment variable before starting:

```bash
# Mac / Linux
PORT=9000 python main.py

# Windows
set PORT=9000 && python main.py
```

---

## Troubleshooting

### `ModuleNotFoundError: No module named 'ultralytics'`

You forgot to activate your virtual environment, or skipped Step 3.

```bash
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

### `FileNotFoundError: models/best.pt`

The YOLO weights file is missing from the `models/` folder. See Step 4 above.

### EasyOCR is very slow / taking forever

You're running on CPU. This is normal — EasyOCR on CPU can take several seconds per frame. Either:
- Use Google Colab (free GPU), or
- Use a machine with an NVIDIA GPU and install CUDA PyTorch (see Step 3)

### `Address already in use` error

Another process is using port 8000. Either stop it, or use a different port:

```bash
PORT=8001 python main.py
```

### Video processed but no plates detected

1. Lower the confidence threshold in the UI (try 0.1–0.2)
2. Make sure your `best.pt` is actually a license plate detector (not a general model)
3. Check that the video resolution is high enough to read plate text

### The browser shows "connection refused"

Make sure `python main.py` is still running in your terminal. The server stops when you close the terminal.

---

## Quick Reference

| Task | What to do |
|---|---|
| Add authorized plates | Edit `AUTHORIZED_PLATES` in `app/config.py` |
| Use custom model | Change `MODEL_PATH` in `app/config.py` |
| Find output videos | Look in the `outputs/` folder |
| Open API docs | Visit `http://localhost:8000/docs` |
| Stop the server | Press `Ctrl+C` in the terminal |
| Deactivate venv | Type `deactivate` in the terminal |
