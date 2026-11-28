import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Storage Paths
IS_SERVERLESS = bool(os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"))

if IS_SERVERLESS:
    BASE_STORAGE = Path("/tmp")
    DATA_DIR = BASE_STORAGE / "data"
    CACHE_DIR = BASE_STORAGE / "cache"
    TEXT_DIR = BASE_STORAGE / "text"
    OUTPUT_DIR = BASE_STORAGE / "output"
    SAMPLES_DIR = BASE_DIR / "samples"
else:
    DATA_DIR = BASE_DIR / os.getenv("DATA_DIR", "data")
    CACHE_DIR = BASE_DIR / os.getenv("CACHE_DIR", "data/cache")
    TEXT_DIR = BASE_DIR / os.getenv("TEXT_DIR", "data/text")
    OUTPUT_DIR = BASE_DIR / os.getenv("OUTPUT_DIR", "data/output")
    SAMPLES_DIR = BASE_DIR / "samples"

for d in [DATA_DIR, CACHE_DIR, TEXT_DIR, OUTPUT_DIR]:
    try:
        d.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        pass

# Watcher Settings
WATCHER_POLL_INTERVAL = int(os.getenv("WATCHER_POLL_INTERVAL_SECONDS", "60"))
WATCHER_ENABLED = os.getenv("WATCHER_ENABLED", "true").lower() in ("true", "1", "yes")

# Server Settings
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))

# LLM Settings
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini").lower()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Master NSE & BSE Target Equities Directory
MASTER_JSON_PATH = BASE_DIR / "src" / "data" / "nse_bse_master.json"
TARGET_COMPANIES = {}
if MASTER_JSON_PATH.exists():
    try:
        import json
        with open(MASTER_JSON_PATH, "r", encoding="utf-8") as _mf:
            for _item in json.load(_mf):
                TARGET_COMPANIES[_item["nse_symbol"]] = {
                    "company": _item["company"],
                    "scrip_code": _item["scrip_code"],
                    "nse_symbol": _item["nse_symbol"],
                    "sector": _item["sector"],
                    "isin": _item.get("isin", ""),
                    "cap": _item.get("cap", "Large Cap")
                }
    except Exception as e:
        pass

# Fallback default definitions if master JSON is absent
if not TARGET_COMPANIES:
    TARGET_COMPANIES = {
        "INFY": {"company": "Infosys Limited", "scrip_code": "500209", "nse_symbol": "INFY", "sector": "Information Technology"},
        "TCS": {"company": "Tata Consultancy Services Limited", "scrip_code": "532540", "nse_symbol": "TCS", "sector": "Information Technology"},
        "WIPRO": {"company": "Wipro Limited", "scrip_code": "507685", "nse_symbol": "WIPRO", "sector": "Information Technology"},
        "ICICIBANK": {"company": "ICICI Bank Limited", "scrip_code": "532174", "nse_symbol": "ICICIBANK", "sector": "Banking & Financial Services"},
        "HDFCBANK": {"company": "HDFC Bank Limited", "scrip_code": "500180", "nse_symbol": "HDFCBANK", "sector": "Banking & Financial Services"},
        "SBIN": {"company": "State Bank of India", "scrip_code": "500112", "nse_symbol": "SBIN", "sector": "Banking & Financial Services"},
        "SUNPHARMA": {"company": "Sun Pharmaceutical Industries Limited", "scrip_code": "524715", "nse_symbol": "SUNPHARMA", "sector": "Pharmaceuticals & Healthcare"},
        "DRREDDY": {"company": "Dr. Reddy's Laboratories Limited", "scrip_code": "500124", "nse_symbol": "DRREDDY", "sector": "Pharmaceuticals & Healthcare"},
        "MARUTI": {"company": "Maruti Suzuki India Limited", "scrip_code": "532500", "nse_symbol": "MARUTI", "sector": "Automobile & Manufacturing"},
        "TATAMOTORS": {"company": "Tata Motors Limited", "scrip_code": "500570", "nse_symbol": "TATAMOTORS", "sector": "Automobile & Manufacturing"},
        "RELIANCE": {"company": "Reliance Industries Limited", "scrip_code": "500325", "nse_symbol": "RELIANCE", "sector": "Conglomerate & Energy"},
        "BHARTIARTL": {"company": "Bharti Airtel Limited", "scrip_code": "532454", "nse_symbol": "BHARTIARTL", "sector": "Telecommunications"},
        "LT": {"company": "Larsen & Toubro Limited", "scrip_code": "500510", "nse_symbol": "LT", "sector": "Infrastructure & Engineering"},
    }

# NSE & BSE HTTP Headers
NSE_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/companies-listing/corporate-filings/announcements",
}

BSE_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Origin": "https://www.bseindia.com",
    "Referer": "https://www.bseindia.com/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-site",
}
