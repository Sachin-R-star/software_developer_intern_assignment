import json
import time
from pathlib import Path
from typing import List, Dict, Optional, Any
from .config import DATA_DIR, TEXT_DIR, OUTPUT_DIR, SAMPLES_DIR, TARGET_COMPANIES
from .models import FilingItem, FilingType, ConcallSummary, WebSocketEventType
from .ingest import NSEWatcher, BSEWatcher, Deduplicator, ResilientDownloader, FilingClassifier
from .extract import PDFExtractor
from .summarize import ConcallSummarizer
from .serve.websocket_manager import ws_manager


class ConcallPipeline:
    """
    Unified end-to-end real-time concall pipeline.
    Connects:
    [ 1. WATCH & INGEST ] -> [ 2. EXTRACT ] -> [ 3. SUMMARIZE ] -> [ 4. SERVE & STREAM ]
    """

    def __init__(self):
        self.deduplicator = Deduplicator()
        self.downloader = ResilientDownloader()
        self.extractor = PDFExtractor()
        self.summarizer = ConcallSummarizer()
        self.nse_watcher = NSEWatcher()
        self.bse_watcher = BSEWatcher()

        self.summaries: Dict[str, ConcallSummary] = {}
        self.recent_filings: List[Dict[str, Any]] = []
        self._load_stored_summaries()

    def _load_stored_summaries(self):
        """Loads all existing summaries from disk into memory on startup."""
        json_files = []
        for d in [OUTPUT_DIR, SAMPLES_DIR]:
            try:
                if d.exists():
                    json_files.extend(list(d.glob("*.json")))
                    json_files.extend(list(d.glob("*/*.json")))
            except Exception:
                pass

        for path in json_files:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    summary = ConcallSummary(**data)
                    if not summary.sector:
                        target_info = TARGET_COMPANIES.get((summary.nse_symbol or "").upper(), {})
                        summary.sector = target_info.get("sector")
                    key = f"{summary.nse_symbol}_{summary.quarter}"
                    self.summaries[key] = summary
            except Exception:
                pass

    async def process_filing(self, filing: FilingItem, force: bool = False) -> Optional[ConcallSummary]:
        """
        Executes full pipeline for a single corporate filing disclosure.
        """
        quarter = FilingClassifier.extract_quarter(
            f"{filing.title} {filing.description} {filing.source_url}",
            fallback_date=filing.filing_date,
        )

        # Check deduplication
        if not force and self.deduplicator.is_duplicate_filing(filing, quarter):
            return None

        # Record filing in recent list
        filing_dict = filing.model_dump()
        filing_dict["quarter"] = quarter
        self.recent_filings.insert(0, filing_dict)
        if len(self.recent_filings) > 100:
            self.recent_filings.pop()

        # Handle Bonus: Audio Recording Only (Transcript Pending)
        if filing.filing_type == FilingType.AUDIO_RECORDING:
            print(f"[Pipeline] 🎙️ Audio Recording filed for {filing.company} ({quarter}) - Transcript awaited.")
            await ws_manager.broadcast(
                WebSocketEventType.AUDIO_ONLY_FILED,
                {
                    "company": filing.company,
                    "symbol": filing.nse_symbol or filing.scrip_code,
                    "quarter": quarter,
                    "filing_date": filing.filing_date,
                    "audio_url": filing.audio_url or filing.source_url,
                    "source": filing.source.value,
                    "status": "Audio recording filed; awaiting transcript disclosure",
                },
            )
            self.deduplicator.mark_seen(filing, quarter)
            return None

        # Only process transcript disclosures
        if filing.filing_type != FilingType.TRANSCRIPT:
            return None

        print(f"\n[Pipeline] 🚀 New Concall Transcript Detected: {filing.company} ({filing.nse_symbol}) [{quarter}]")
        await ws_manager.broadcast(
            WebSocketEventType.FILING_DETECTED,
            {
                "company": filing.company,
                "symbol": filing.nse_symbol or filing.scrip_code,
                "quarter": quarter,
                "filing_date": filing.filing_date,
                "source": filing.source.value,
                "source_url": filing.source_url,
            },
        )

        # Stage 1: Download underlying PDF
        if not filing.source_url:
            print(f"[Pipeline] No source URL for filing {filing.id}")
            return None

        pdf_path = self.downloader.download_file(filing.source_url, source=filing.source.value)
        if not pdf_path:
            print(f"[Pipeline] Failed to download PDF from {filing.source_url}")
            return None

        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()

        if not force and self.deduplicator.is_duplicate_content(pdf_bytes):
            print(f"[Pipeline] Skipped: Identical PDF content already processed.")
            self.deduplicator.mark_seen(filing, quarter, pdf_bytes)
            return None

        # Stage 2: Extract text & structure dialogue
        await ws_manager.broadcast(
            WebSocketEventType.EXTRACTION_STARTED,
            {"company": filing.company, "quarter": quarter},
        )
        t_extract_start = time.time()
        extracted = self.extractor.extract_from_pdf(pdf_path)

        # Save clean text transcript
        canonical_key = self.deduplicator.generate_canonical_key(filing, quarter)
        text_file = TEXT_DIR / f"{canonical_key}.txt"
        with open(text_file, "w", encoding="utf-8") as f:
            f.write(extracted.clean_text)

        await ws_manager.broadcast(
            WebSocketEventType.EXTRACTION_COMPLETE,
            {
                "company": filing.company,
                "quarter": quarter,
                "page_count": extracted.page_count,
                "char_count": extracted.char_count,
                "executives": extracted.sections.detected_executives[:5],
                "analysts": extracted.sections.detected_analysts[:5],
                "turns_count": len(extracted.sections.turns),
                "is_ocr": extracted.is_ocr_fallback,
                "duration_sec": round(time.time() - t_extract_start, 2),
            },
        )

        # Stage 3: AI Summarization
        await ws_manager.broadcast(
            WebSocketEventType.SUMMARY_STARTED,
            {"company": filing.company, "quarter": quarter},
        )
        summary = self.summarizer.generate_summary(filing, extracted, quarter)
        if not summary.sector:
            target_info = TARGET_COMPANIES.get((filing.nse_symbol or "").upper(), {})
            summary.sector = target_info.get("sector")

        # Save JSON output
        json_file = OUTPUT_DIR / f"{canonical_key}.json"
        with open(json_file, "w", encoding="utf-8") as f:
            f.write(summary.model_dump_json(indent=2))

        # Save Markdown output
        md_file = OUTPUT_DIR / f"{canonical_key}.md"
        with open(md_file, "w", encoding="utf-8") as f:
            f.write(summary.to_markdown())

        # Index in memory
        summary_key = f"{summary.nse_symbol}_{summary.quarter}"
        self.summaries[summary_key] = summary

        # Mark seen
        self.deduplicator.mark_seen(filing, quarter, pdf_bytes)
        filing.processed = True

        # Stage 4: Broadcast real-time summary to WebSocket subscribers
        print(f"[Pipeline] ✅ Summary Generated & Broadcasted: {summary.company} ({summary.quarter})")
        await ws_manager.broadcast(
            WebSocketEventType.NEW_SUMMARY,
            {
                "summary": summary.model_dump(),
                "markdown": summary.to_markdown(),
            },
        )

        return summary

    async def run_watcher_cycle(self):
        """
        Executes one polling cycle checking both NSE and BSE for newly filed concalls.
        """
        # 1. Fetch NSE announcements
        try:
            nse_filings = self.nse_watcher.fetch_latest_announcements()
            for f in nse_filings:
                if f.filing_type in (FilingType.TRANSCRIPT, FilingType.AUDIO_RECORDING):
                    await self.process_filing(f)
        except Exception as e:
            print(f"[Pipeline] Error in NSE watcher cycle: {e}")

        # 2. Fetch BSE announcements
        try:
            bse_filings = self.bse_watcher.fetch_latest_announcements(max_pages=1)
            for f in bse_filings:
                if f.filing_type in (FilingType.TRANSCRIPT, FilingType.AUDIO_RECORDING):
                    await self.process_filing(f)
        except Exception as e:
            print(f"[Pipeline] Error in BSE watcher cycle: {e}")

    async def backfill_company(self, symbol_or_code: str, force: bool = False) -> List[ConcallSummary]:
        """
        Bonus: Backfill mode — pull historical concalls for a company on demand.
        """
        processed_summaries = []
        symbol_upper = symbol_or_code.upper()
        target_info = TARGET_COMPANIES.get(symbol_upper, {})
        scrip_code = target_info.get("scrip_code")

        print(f"[Backfill] Starting on-demand concall backfill for {symbol_upper} (Scrip: {scrip_code})...")

        # 1. Fetch from NSE by symbol
        nse_filings = self.nse_watcher.fetch_company_announcements(symbol_upper)
        concall_filings = [f for f in nse_filings if f.filing_type == FilingType.TRANSCRIPT]
        print(f"[Backfill] Found {len(concall_filings)} transcript filings on NSE for {symbol_upper}")

        # Process the latest 2 concalls for the company
        for filing in concall_filings[:2]:
            res = await self.process_filing(filing, force=force)
            if res:
                processed_summaries.append(res)

        # 2. If no transcripts found on NSE, check BSE by scrip code
        if not processed_summaries and scrip_code:
            bse_filings = self.bse_watcher.fetch_company_announcements(scrip_code)
            bse_concalls = [f for f in bse_filings if f.filing_type == FilingType.TRANSCRIPT]
            print(f"[Backfill] Found {len(bse_concalls)} transcript filings on BSE for {scrip_code}")
            for filing in bse_concalls[:2]:
                res = await self.process_filing(filing, force=force)
                if res:
                    processed_summaries.append(res)

        return processed_summaries


# Global pipeline instance
pipeline = ConcallPipeline()
