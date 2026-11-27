import json
import hashlib
import re
from pathlib import Path
from typing import Optional, Set
from src.config import DATA_DIR
from src.models import FilingItem


class Deduplicator:
    """
    Prevents duplicate processing of filings across NSE and BSE.
    A single corporate concall filing is routinely published on both exchanges
    within minutes of each other.

    De-duplication strategies:
    1. Exact Filing ID (unique to exchange)
    2. Canonical key: (normalized_company_symbol + quarter + filing_date)
    3. Content Hash: SHA-256 hash of the downloaded PDF
    """

    def __init__(self, persistence_file: Optional[Path] = None):
        self.persistence_file = persistence_file or (DATA_DIR / "seen_filings.json")
        self.seen_ids: Set[str] = set()
        self.seen_canonical_keys: Set[str] = set()
        self.seen_content_hashes: Set[str] = set()
        self._load()

    def _normalize_name(self, name: str) -> str:
        clean = re.sub(r"[^a-zA-Z0-9]", "", (name or "").upper())
        for suffix in ["LIMITED", "LTD", "INDIA", "CORP", "CORPORATION"]:
            if clean.endswith(suffix):
                clean = clean[: -len(suffix)]
        return clean

    def generate_canonical_key(self, item: FilingItem, quarter: str) -> str:
        # Use symbol if available, otherwise normalized company name
        sym = (item.nse_symbol or item.scrip_code or self._normalize_name(item.company)).upper()
        # Extract clean YYYYMMDD date if possible
        date_clean = re.sub(r"[^0-9]", "", item.filing_date)[:8] or item.filing_date[:10]
        q_clean = re.sub(r"\s+", "", quarter.upper())
        return f"{sym}_{q_clean}_{date_clean}"

    def is_duplicate_filing(self, item: FilingItem, quarter: str) -> bool:
        """Check if filing ID or canonical filing key has already been seen."""
        if item.id in self.seen_ids:
            return True

        canonical_key = self.generate_canonical_key(item, quarter)
        if canonical_key in self.seen_canonical_keys:
            return True

        return False

    def is_duplicate_content(self, pdf_bytes: bytes) -> bool:
        """Check if identical PDF content has already been processed."""
        content_hash = hashlib.sha256(pdf_bytes).hexdigest()
        if content_hash in self.seen_content_hashes:
            return True
        return False

    def mark_seen(self, item: FilingItem, quarter: str, pdf_bytes: Optional[bytes] = None):
        """Record filing as processed and persist state to disk."""
        self.seen_ids.add(item.id)
        canonical_key = self.generate_canonical_key(item, quarter)
        self.seen_canonical_keys.add(canonical_key)
        item.dedup_key = canonical_key

        if pdf_bytes:
            content_hash = hashlib.sha256(pdf_bytes).hexdigest()
            self.seen_content_hashes.add(content_hash)

        self._save()

    def _save(self):
        try:
            data = {
                "seen_ids": list(self.seen_ids),
                "seen_canonical_keys": list(self.seen_canonical_keys),
                "seen_content_hashes": list(self.seen_content_hashes),
            }
            with open(self.persistence_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"[Deduplicator] Warning: Failed to persist seen filings: {e}")

    def _load(self):
        if self.persistence_file.exists():
            try:
                with open(self.persistence_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.seen_ids = set(data.get("seen_ids", []))
                    self.seen_canonical_keys = set(data.get("seen_canonical_keys", []))
                    self.seen_content_hashes = set(data.get("seen_content_hashes", []))
            except Exception as e:
                print(f"[Deduplicator] Warning: Failed to load seen filings: {e}")
