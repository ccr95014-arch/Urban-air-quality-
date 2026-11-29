"""
Entry point to launch PranaRakshak (प्राणरक्षक).
"""

import sys
import socket
import uvicorn

def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) == 0

def find_available_port(start_port: int = 8000, max_port: int = 8020) -> int:
    for p in range(start_port, max_port):
        if not is_port_in_use(p):
            return p
    return start_port

if __name__ == "__main__":
    port = find_available_port(8000)
    print("=" * 65)
    print("   PranaRakshak (प्राणरक्षक) — Winter Smog & Clean Air Assistant")
    print("=" * 65)
    print(f"🚀 Starting PranaRakshak web server on: http://127.0.0.1:{port}")
    print("🌿 Powered by Google Gemini GenAI & Aerosol Physics Modeling")
    print("=" * 65)
    
    uvicorn.run("app.main:app", host="127.0.0.1", port=port, reload=False, log_level="info")
