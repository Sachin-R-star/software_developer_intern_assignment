"""
Finosauras Real-Time Concall Pipeline
One Command to bring everything up: Watcher + UI + WebSocket + REST API.

Usage:
    python run.py
"""
import sys
import uvicorn
from src.config import HOST, PORT


def main():
    print("=" * 70)
    print("  🦖 FINOSAURAS REAL-TIME CONCALL PIPELINE")
    print("  NSE & BSE Filings · Automated Extraction · AI Summaries · WebSocket")
    print("=" * 70)
    print(f"  * Web Dashboard:  http://localhost:{PORT}")
    print(f"  * WebSocket Feed: ws://localhost:{PORT}/ws")
    print(f"  * API Docs:       http://localhost:{PORT}/docs")
    print("=" * 70)

    uvicorn.run(
        "src.serve.app:app",
        host=HOST,
        port=PORT,
        reload=False,
        log_level="info",
    )


if __name__ == "__main__":
    main()
