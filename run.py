"""One-command launcher for FraudGuard AI."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import uvicorn

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def main() -> None:
    """Start the FastAPI + frontend web server."""
    host = os.getenv("FRAUDGUARD_HOST", "127.0.0.1")
    port = int(os.getenv("FRAUDGUARD_PORT", "8000"))
    print(f"Starting FraudGuard AI at http://{host}:{port} (API docs at http://{host}:{port}/docs)")
    uvicorn.run("backend.app.main:app", host=host, port=port, reload=False)


if __name__ == "__main__":
    main()
