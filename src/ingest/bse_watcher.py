import tempfile
from typing import List, Optional
from pathlib import Path
from ..config import BSE_HEADERS, TARGET_COMPANIES
from ..models import FilingItem, FilingType, FilingSource
from .classifier import FilingClassifier


class BSEWatcher:
    """
    Watches BSE Corporate Announcements feed for new concall filings and transcripts.
    Uses bse package wrapper with direct HTTP fallback.
    """

    BSE_ATTACH_BASE = "https://www.bseindia.com/xml-data/corpfiling/AttachLive/"

    def __init__(self):
        try:
            self._temp_dir = tempfile.TemporaryDirectory(dir=tempfile.gettempdir())
        except Exception:
            self._temp_dir = tempfile.TemporaryDirectory()
        self._bse_client = None

    def _get_client(self):
        if self._bse_client is None:
            from bse import BSE
            self._bse_client = BSE(self._temp_dir.name)
        return self._bse_client

    def fetch_latest_announcements(self, max_pages: int = 1) -> List[FilingItem]:
        """Fetches the latest corporate announcements stream from BSE."""
        filings = []
        try:
            client = self._get_client()
            for page in range(1, max_pages + 1):
                res = client.announcements(page_no=page)
                table = res.get("Table", [])
                filings.extend(self._parse_bse_items(table))
        except Exception as e:
            print(f"[BSEWatcher] Error fetching BSE announcements: {e}")

        return filings

    def fetch_company_announcements(self, scrip_code: str) -> List[FilingItem]:
        """Fetches historic announcements for a specific BSE scrip code (Backfill mode)."""
        filings = []
        try:
            client = self._get_client()
            res = client.announcements(page_no=1, scripcode=str(scrip_code))
            table = res.get("Table", [])
            filings.extend(self._parse_bse_items(table))
        except Exception as e:
            print(f"[BSEWatcher] Error fetching BSE scrip {scrip_code}: {e}")

        return filings

    def _parse_bse_items(self, items: List[dict]) -> List[FilingItem]:
        filings = []
        for raw in items:
            scrip_cd = str(raw.get("SCRIP_CD") or "")
            company_name = str(raw.get("SLONGNAME") or "")
            news_sub = str(raw.get("NEWSSUB") or "")
            headline = str(raw.get("HEADLINE") or "")
            category = str(raw.get("CATEGORYNAME") or "")
            subcat = str(raw.get("SUBCATNAME") or "")
            att_name = str(raw.get("ATTACHMENTNAME") or "")
            date_str = str(raw.get("DT_TM") or raw.get("DissemDT") or "")
            news_id = str(raw.get("NEWSID") or raw.get("RECORDID") or hash(f"{scrip_cd}_{date_str}"))

            # Build direct PDF URL if attachment name exists
            source_url = f"{self.BSE_ATTACH_BASE}{att_name}" if att_name else ""

            # Check audio flag
            has_audio = bool(raw.get("AUDIO_VIDEO_FILE") or "audio" in f"{category} {subcat} {headline}".lower())

            filing_type, _ = FilingClassifier.classify(
                title=f"{headline} {subcat}",
                description=f"{news_sub} {category}",
                attachment_filename=att_name,
                has_audio_flag=has_audio,
            )

            # Match symbol if known
            nse_symbol = None
            for sym, info in TARGET_COMPANIES.items():
                if info.get("scrip_code") == scrip_cd:
                    nse_symbol = sym
                    break

            audio_url = None
            if has_audio:
                audio_url = raw.get("AUDIO_VIDEO_FILE") or FilingClassifier.extract_audio_url(f"{news_sub} {headline}")

            filing = FilingItem(
                id=f"BSE_{news_id}",
                source=FilingSource.BSE,
                company=company_name,
                scrip_code=scrip_cd,
                nse_symbol=nse_symbol,
                filing_type=filing_type,
                filing_date=date_str,
                title=headline or news_sub,
                description=news_sub,
                source_url=source_url,
                has_xbrl=bool(raw.get("XML_NAME")),
                audio_url=audio_url,
                file_size_bytes=raw.get("Fld_Attachsize"),
            )
            filings.append(filing)

        return filings
