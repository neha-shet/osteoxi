#!/usr/bin/env python3
"""
OsteoXAI Runner Script
Launches the FastAPI backend and opens the Web PACS workstation in the default browser.
"""

import os
import sys
import webbrowser
import time
import uvicorn

import argparse
import socket

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def main():
    parser = argparse.ArgumentParser(description="OsteoXAI Server Runner")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host address (default: 0.0.0.0 for LAN access)")
    parser.add_argument("--port", type=int, default=8000, help="Port number (default: 8000)")
    parser.add_argument("--no-browser", action="store_true", help="Do not open browser automatically")
    args = parser.parse_args()

    local_ip = get_local_ip()

    print("=" * 70)
    print("  OsteoXAI • Hybrid Explainable Bone Oncology AI Diagnostic System")
    print("=" * 70)
    print(f"  * Localhost:     http://localhost:{args.port}")
    print(f"  * Local Network: http://{local_ip}:{args.port}")
    print("=" * 70)
    
    # Open browser after slight delay
    if not args.no_browser:
        def open_browser():
            time.sleep(1.5)
            webbrowser.open(f"http://localhost:{args.port}")
            
        import threading
        threading.Thread(target=open_browser, daemon=True).start()
    
    # Start Uvicorn server
    backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend")
    sys.path.insert(0, backend_dir)
    
    uvicorn.run("backend.server:app", host=args.host, port=args.port, reload=False)

if __name__ == "__main__":
    main()
