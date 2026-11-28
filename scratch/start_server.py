import sys
import os

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

print(f"Project root added to sys.path: {PROJECT_ROOT}", flush=True)

import uvicorn

if __name__ == "__main__":
    print("Starting OsteoXAI uvicorn server on port 8001...", flush=True)
    uvicorn.run("backend.investigational_5class.api:app", host="127.0.0.1", port=8001, log_level="info")
