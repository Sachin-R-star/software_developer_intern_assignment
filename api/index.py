import os
import sys
from pathlib import Path

# Ensure project root is in sys.path
root = Path(__file__).resolve().parent.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

from src.serve.app import app

# Export for Vercel Serverless
__all__ = ["app"]
