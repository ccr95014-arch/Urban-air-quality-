"""
Root ASGI entrypoint for Render, Railway, Heroku, and Uvicorn deployments.
"""

import os
import sys
from pathlib import Path

# Add project root to sys.path
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.main import app  # noqa: E402

__all__ = ["app"]

if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", "8000"))
    host = os.environ.get("HOST", "0.0.0.0")  # noqa: S104  # Required by Render/Procfile PaaS runtime
    uvicorn.run("main:app", host=host, port=port, log_level="info")
