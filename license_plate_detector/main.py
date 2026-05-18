"""
main.py — Entry point. Run this to start the local server.

Usage:
    python main.py

Then open http://localhost:8000 in your browser.
"""

import uvicorn
from app.config import HOST, PORT
from app.server import app  # noqa: F401  (import triggers model loading)

if __name__ == "__main__":
    print("=" * 55)
    print(f"🚀  Starting Parking Management System")
    print(f"🌐  Open in browser: http://localhost:{PORT}")
    print(f"📡  API docs:        http://localhost:{PORT}/docs")
    print("=" * 55)
    uvicorn.run("app.server:app", host=HOST, port=PORT, reload=False)
