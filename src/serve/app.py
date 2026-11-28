import asyncio
import json
import os
import sys
import time
from pathlib import Path

# Ensure project root is in sys.path
root_dir = Path(__file__).resolve().parent.parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from typing import Dict, Any, Optional
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, PlainTextResponse, FileResponse
from src.config import HOST, PORT, WATCHER_POLL_INTERVAL, WATCHER_ENABLED, TARGET_COMPANIES
from src.models import WebSocketEventType, WebSocketMessage
from src.pipeline import pipeline
from src.serve.websocket_manager import ws_manager

STATIC_DIR = Path(__file__).parent / "static"
try:
    STATIC_DIR.mkdir(parents=True, exist_ok=True)
except Exception:
    pass

watcher_task: Optional[asyncio.Task] = None
pipeline_start_time = time.time()


async def background_watcher_loop():
    """Unattended real-time watcher loop running in the background."""
    print(f"[Watcher] 🛡️ Unattended Concall Watcher started (Interval: {WATCHER_POLL_INTERVAL}s)")
    while True:
        try:
            await pipeline.run_watcher_cycle()
            await ws_manager.broadcast(
                WebSocketEventType.WATCHER_HEARTBEAT,
                {
                    "timestamp": time.time(),
                    "total_summaries": len(pipeline.summaries),
                    "recent_filings_count": len(pipeline.recent_filings),
                },
            )
        except Exception as e:
            print(f"[Watcher] Error in watcher loop: {e}")
        await asyncio.sleep(WATCHER_POLL_INTERVAL)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Start unattended background watcher (skipped in Vercel serverless environment)
    global watcher_task
    if WATCHER_ENABLED and not os.getenv("VERCEL"):
        watcher_task = asyncio.create_task(background_watcher_loop())
    yield
    # Shutdown: Cancel background watcher
    if watcher_task and not watcher_task.done():
        watcher_task.cancel()


app = FastAPI(
    title="Finosauras Real-Time Concall Pipeline",
    description="Real-time ingestion, extraction, and AI summarization of NSE/BSE Earnings Call Transcripts",
    version="1.0.0",
    lifespan=lifespan,
)

# Serve static frontend files
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
async def serve_dashboard():
    """Serves the minimal real-time web UI."""
    index_file = STATIC_DIR / "index.html"
    try:
        if index_file.exists():
            with open(index_file, "r", encoding="utf-8") as f:
                return f.read()
    except Exception:
        pass
    return "<h1>Finosauras Concall Pipeline Dashboard</h1><p>Active</p><p><a href='/api/status'>Status</a> | <a href='/api/summaries'>Summaries</a></p>"


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    Real-time WebSocket feed endpoint for downstream services and UI.
    Streams new concall filings, extraction status, and generated summaries.
    """
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive & handle incoming client messages (e.g. ping/backfill)
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)


@app.get("/api/status")
async def get_status():
    """Returns real-time pipeline status and statistics."""
    return {
        "status": "healthy",
        "uptime_seconds": round(time.time() - pipeline_start_time, 1),
        "watcher_enabled": WATCHER_ENABLED,
        "watcher_poll_interval_sec": WATCHER_POLL_INTERVAL,
        "total_summaries_count": len(pipeline.summaries),
        "recent_filings_count": len(pipeline.recent_filings),
        "active_websocket_clients": len(ws_manager.active_connections),
        "target_companies": TARGET_COMPANIES,
    }


@app.get("/api/summaries")
async def list_summaries():
    """Returns list of all generated concall summaries."""
    return [summary.model_dump() for summary in pipeline.summaries.values()]


@app.get("/api/summaries/{symbol}")
async def get_summary_by_symbol(symbol: str):
    """Gets the latest summary for a specific company symbol (e.g., INFY, TCS)."""
    sym_upper = symbol.upper()
    matches = [s for s in pipeline.summaries.values() if s.nse_symbol == sym_upper or s.scrip_code == sym_upper]
    if not matches:
        raise HTTPException(status_code=404, detail=f"No summary found for {symbol}")
    return matches[0].model_dump()


@app.get("/api/summaries/{symbol}/markdown", response_class=PlainTextResponse)
async def get_summary_markdown(symbol: str):
    """Gets the clean Markdown summary for a specific company."""
    sym_upper = symbol.upper()
    matches = [s for s in pipeline.summaries.values() if s.nse_symbol == sym_upper or s.scrip_code == sym_upper]
    if not matches:
        raise HTTPException(status_code=404, detail=f"No summary found for {symbol}")
    return matches[0].to_markdown()


@app.get("/api/filings")
async def list_recent_filings():
    """Returns recent corporate disclosures detected by the watchers."""
    return pipeline.recent_filings[:50]


@app.get("/api/companies/master")
async def get_master_directory():
    """Returns the comprehensive NSE & BSE Equities Master Directory."""
    master_file = root_dir / "src" / "data" / "nse_bse_master.json"
    if master_file.exists():
        try:
            with open(master_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return list(TARGET_COMPANIES.values())


@app.post("/api/backfill/{symbol}")
async def trigger_backfill(symbol: str, background_tasks: BackgroundTasks):
    """
    Bonus: On-demand backfill trigger for a company.
    Fetches historical concall filings, extracts them, and generates summaries.
    """
    sym_upper = symbol.upper()
    background_tasks.add_task(pipeline.backfill_company, sym_upper)
    return {"message": f"Backfill task scheduled for {sym_upper}", "symbol": sym_upper}


@app.post("/api/watcher/trigger")
async def trigger_watcher_cycle(background_tasks: BackgroundTasks):
    """Manually triggers an immediate watcher poll cycle."""
    background_tasks.add_task(pipeline.run_watcher_cycle)
    return {"message": "Watcher poll cycle triggered"}
