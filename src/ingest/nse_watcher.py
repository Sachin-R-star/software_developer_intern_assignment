import time
import requests
from typing import List, Optional
from ..config import NSE_HEADERS, TARGET_COMPANIES
from ..models import FilingItem, FilingType, FilingSource
from .classifier import FilingClassifier


class NSEWatcher:
    """
    Watches NSE Corporate Announcements feed for new concall filings and transcripts.
    Also supports backfill mode to pull historic filings for specific symbols.
    """

    ANNOUNCEMENTS_URL = "https://www.nseindia.com/api/corporate-announcements?index=equities"
    HOME_URL = "https://www.nseindia.com"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(NSE_HEADERS)
        self._session_initialized = False

    def _init_session(self):
        """Visits NSE homepage to initialize cookies if required."""
        if self._session_initialized:
            return
        try:
            self.session.get(self.HOME_URL, timeout=10)
            self._session_initialized = True
        except Exception:
            pass

    def fetch_latest_announcements(self) -> List[FilingItem]:
        """Fetches the latest corporate announcements stream from NSE."""
        self._init_session()
        try:
            resp = self.session.get(self.ANNOUNCEMENTS_URL, timeout=12)
            if resp.status_code == 403:
                # Re-initialize session and retry
                self._init_session()
                resp = self.session.get(self.ANNOUNCEMENTS_URL, timeout=12)

            if resp.status_code != 200:
                print(f"[NSEWatcher] Non-200 status code: {resp.status_code}")
                return []

            data = resp.json()
            if not isinstance(data, list):
                return []

            return self._parse_announcements(data)
        except Exception as e:
            print(f"[NSEWatcher] Error fetching announcements: {e}")
            return []

    def fetch_company_announcements(self, symbol: str) -> List[FilingItem]:
        """Fetches announcements for a specific company symbol (Backfill mode)."""
        url = f"{self.ANNOUNCEMENTS_URL}&symbol={symbol.upper()}"
        try:
            resp = self.session.get(url, timeout=12)
            if resp.status_code != 200:
                self._init_session()
                resp = self.session.get(url, timeout=12)

            if resp.status_code != 200:
                print(f"[NSEWatcher] Failed fetching symbol {symbol}: {resp.status_code}")
                return []

            data = resp.json()
            if not isinstance(data, list):
                return []

            return self._parse_announcements(data)
        except Exception as e:
            print(f"[NSEWatcher] Error fetching symbol {symbol}: {e}")
            return []

    def _parse_announcements(self, items: List[dict]) -> List[FilingItem]:
        filings = []
        for raw in items:
            symbol = raw.get("symbol", "").strip()
            company_name = raw.get("sm_name", symbol)
            desc = raw.get("desc", "")
            att_text = raw.get("attchmntText", "")
            att_file = raw.get("attchmntFile", "")
            date_str = raw.get("an_dt", "")
            seq_id = str(raw.get("seq_id") or raw.get("dt") or hash(f"{symbol}_{date_str}"))

            # Determine classification
            filing_type, _ = FilingClassifier.classify(
                title=desc,
                description=att_text,
                attachment_filename=att_file,
                has_audio_flag=bool(raw.get("voiceUrl") or "voice" in desc.lower()),
            )

            # Look up scrip code if known
            scrip_code = None
            if symbol in TARGET_COMPANIES:
                scrip_code = TARGET_COMPANIES[symbol].get("scrip_code")

            # Extract audio URL if available
            audio_url = raw.get("voiceUrl") or FilingClassifier.extract_audio_url(f"{desc} {att_text}")

            size_val = raw.get("fileSize")
            filing = FilingItem(
                id=f"NSE_{seq_id}",
                source=FilingSource.NSE,
                company=company_name,
                scrip_code=scrip_code,
                nse_symbol=symbol,
                filing_type=filing_type,
                filing_date=date_str,
                title=desc,
                description=att_text,
                source_url=att_file,
                has_xbrl=bool(raw.get("hasXbrl")),
                audio_url=audio_url,
                file_size_display=str(size_val) if size_val else None,
            )
            filings.append(filing)

        return filings
