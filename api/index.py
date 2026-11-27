import sys
import traceback
from pathlib import Path

# Ensure project root is in sys.path
root = Path(__file__).resolve().parent.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

try:
    from src.serve.app import app
except Exception as e:
    from fastapi import FastAPI
    from fastapi.responses import HTMLResponse

    app = FastAPI(title="Finosauras Error Boundary")
    _err_trace = traceback.format_exc()

    @app.get("/{full_path:path}", response_class=HTMLResponse)
    async def render_error(full_path: str = ""):
        return f"""
        <html>
        <head><title>Startup Error</title></head>
        <body style="font-family: monospace; padding: 2rem; background: #0f172a; color: #f87171;">
          <h2>Application Initialization Error</h2>
          <pre style="background: #1e293b; padding: 1rem; border-radius: 8px; overflow-x: auto; color: #e2e8f0;">{_err_trace}</pre>
        </body>
        </html>
        """

__all__ = ["app"]
