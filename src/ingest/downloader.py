import time
import random
import hashlib
from pathlib import Path
from typing import Optional, Dict
import requests
from src.config import CACHE_DIR, NSE_HEADERS, BSE_HEADERS


class ResilientDownloader:
    """
    Downloads corporate filing documents with:
    - Session management & browser headers
    - Rate limiting / gentle pacing
    - Exponential backoff retries with jitter
    - Local file caching (Bonus requirement)
    - Magic bytes verification (%PDF)
    """

    def __init__(self, cache_dir: Optional[Path] = None, min_delay_sec: float = 0.5):
        self.cache_dir = cache_dir or CACHE_DIR
        self.min_delay_sec = min_delay_sec
        self.last_request_time = 0.0
        self.session = requests.Session()

    def _rate_limit(self):
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_delay_sec:
            time.sleep(self.min_delay_sec - elapsed + random.uniform(0.1, 0.3))
        self.last_request_time = time.time()

    def get_cache_path(self, url: str) -> Path:
        url_hash = hashlib.md5(url.encode("utf-8")).hexdigest()
        # Keep original extension if present
        ext = ".pdf" if ".pdf" in url.lower() else ".bin"
        return self.cache_dir / f"{url_hash}{ext}"

    def download_file(
        self,
        url: str,
        source: str = "NSE",
        custom_headers: Optional[Dict[str, str]] = None,
        max_retries: int = 3,
        force_refresh: bool = False,
    ) -> Optional[Path]:
        """
        Downloads filing attachment with caching, retries, and validation.
        Returns Path to local file if successful, None otherwise.
        """
        cached_path = self.get_cache_path(url)
        if not force_refresh and cached_path.exists() and cached_path.stat().st_size > 1000:
            # Verify cached file is valid PDF
            try:
                with open(cached_path, "rb") as f:
                    header = f.read(4)
                if header == b"%PDF":
                    return cached_path
            except Exception:
                pass

        headers = custom_headers or (NSE_HEADERS if source.upper() == "NSE" else BSE_HEADERS)

        for attempt in range(1, max_retries + 1):
            self._rate_limit()
            try:
                # Add Referer if not present
                req_headers = dict(headers)
                if "bseindia" in url.lower():
                    req_headers["Referer"] = "https://www.bseindia.com/"
                elif "nseindia" in url.lower():
                    req_headers["Referer"] = "https://www.nseindia.com/"

                response = self.session.get(url, headers=req_headers, timeout=20, stream=True)

                if response.status_code == 200:
                    content = response.content
                    # Verify PDF magic bytes
                    if len(content) > 10 and content[:4] == b"%PDF":
                        with open(cached_path, "wb") as f:
                            f.write(content)
                        return cached_path
                    else:
                        print(f"[Downloader] Response from {url} is not a valid PDF (len={len(content)})")
                        # Some exchanges redirect or return html error
                        return None
                elif response.status_code in (403, 429, 500, 502, 503, 504):
                    wait = (2 ** attempt) + random.uniform(0.5, 1.5)
                    print(f"[Downloader] HTTP {response.status_code} for {url}. Retrying in {wait:.1f}s (attempt {attempt}/{max_retries})...")
                    time.sleep(wait)
                else:
                    print(f"[Downloader] HTTP error {response.status_code} for {url}")
                    return None
            except Exception as e:
                wait = (2 ** attempt) + random.uniform(0.5, 1.5)
                print(f"[Downloader] Request error: {e}. Retrying in {wait:.1f}s...")
                time.sleep(wait)

        return None
