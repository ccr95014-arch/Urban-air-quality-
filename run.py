"""
Entry point to launch Nirmala Amritvayu (निर्मला अमृतवायु).
Supports local execution and cloud platforms (Render, Railway, Heroku).
"""

import os
import socket

import uvicorn


def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


def find_available_port(start_port: int = 8000, max_port: int = 8020) -> int:
    for p in range(start_port, max_port):
        if not is_port_in_use(p):
            return p
    return start_port


if __name__ == "__main__":
    # Render, Railway, Heroku provide PORT in environment variables
    env_port = os.environ.get("PORT")
    if env_port:
        port = int(env_port)
        host = os.environ.get("HOST", "0.0.0.0")  # noqa: S104  # Required for PaaS container ingress
    else:
        port = find_available_port(8000)
        host = os.environ.get("HOST", "127.0.0.1")

    print("=" * 65)
    print("   Nirmala Amritvayu (निर्मला अमृतवायु) — Clean Air Assistant")
    print("=" * 65)
    print(f"🚀 Starting web server on http://{host}:{port}")
    print("🌿 Powered by Google Gemini GenAI & Aerosol Physics Modeling")
    print("=" * 65)

    uvicorn.run("app.main:app", host=host, port=port, reload=False, log_level="info")
