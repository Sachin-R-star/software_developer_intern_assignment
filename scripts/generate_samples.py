"""
Script to fetch and process sample concall transcripts across diverse sectors:
1. IT: Infosys (INFY)
2. IT: Tata Consultancy Services (TCS)
3. Banking: ICICI Bank (ICICIBANK)
4. Pharma: Sun Pharmaceutical (SUNPHARMA)
5. Auto: Maruti Suzuki (MARUTI)
"""
import asyncio
import shutil
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import SAMPLES_DIR, TARGET_COMPANIES
from src.pipeline import pipeline
from src.models import FilingType


async def generate_samples():
    print("=" * 70)
    print("  Generating End-to-End Samples across Sectors")
    print("=" * 70)

    target_symbols = ["INFY", "TCS", "ICICIBANK", "SUNPHARMA", "MARUTI"]

    for sym in target_symbols:
        print(f"\n--- Processing {sym} ({TARGET_COMPANIES[sym]['sector']}) ---")
        filings = pipeline.nse_watcher.fetch_company_announcements(sym)
        transcripts = [f for f in filings if f.filing_type == FilingType.TRANSCRIPT]
        print(f"Found {len(transcripts)} transcripts for {sym} on NSE.")

        if not transcripts:
            # Check BSE
            scrip = TARGET_COMPANIES[sym]["scrip_code"]
            bse_filings = pipeline.bse_watcher.fetch_company_announcements(scrip)
            transcripts = [f for f in bse_filings if f.filing_type == FilingType.TRANSCRIPT]
            print(f"Found {len(transcripts)} transcripts for {sym} on BSE.")

        if not transcripts:
            print(f"Warning: No concall transcript filing found for {sym}")
            continue

        latest_filing = transcripts[0]
        print(f"Latest Filing: {latest_filing.title} ({latest_filing.filing_date})")
        print(f"PDF URL: {latest_filing.source_url}")

        # Execute full pipeline
        summary = await pipeline.process_filing(latest_filing, force=True)
        if not summary:
            print(f"Failed to produce summary for {sym}")
            continue

        # Organize sample files in samples/<SYMBOL>/
        sample_folder = SAMPLES_DIR / sym
        sample_folder.mkdir(parents=True, exist_ok=True)

        # 1. Copy raw transcript PDF
        cached_pdf = pipeline.downloader.get_cache_path(latest_filing.source_url)
        if cached_pdf.exists():
            shutil.copy2(cached_pdf, sample_folder / "raw_transcript.pdf")
            print(f"Saved: {sample_folder / 'raw_transcript.pdf'} ({cached_pdf.stat().st_size} bytes)")

        # 2. Save extracted clean text
        canonical_key = pipeline.deduplicator.generate_canonical_key(latest_filing, summary.quarter)
        txt_path = pipeline.extractor.extract_from_pdf(cached_pdf)
        with open(sample_folder / "transcript_extracted.txt", "w", encoding="utf-8") as f:
            f.write(txt_path.clean_text)
        print(f"Saved: {sample_folder / 'transcript_extracted.txt'} ({len(txt_path.clean_text)} chars)")

        # 3. Save JSON summary matching required schema
        with open(sample_folder / "summary.json", "w", encoding="utf-8") as f:
            f.write(summary.model_dump_json(indent=2))
        print(f"Saved: {sample_folder / 'summary.json'}")

        # 4. Save Markdown summary
        with open(sample_folder / "summary.md", "w", encoding="utf-8") as f:
            f.write(summary.to_markdown())
        print(f"Saved: {sample_folder / 'summary.md'}")

    print("\n" + "=" * 70)
    print("  Sample Generation Complete!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(generate_samples())
