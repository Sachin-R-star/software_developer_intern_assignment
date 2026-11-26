"""
Bonus: On-demand historical concall backfill CLI tool.

Usage:
    python -m src.backfill --symbol INFY
    python -m src.backfill --all
"""
import asyncio
import argparse
import sys
from src.config import TARGET_COMPANIES
from src.pipeline import pipeline


async def run_backfill(symbol: str, force: bool = False):
    if symbol.upper() == "ALL":
        symbols = list(TARGET_COMPANIES.keys())
    else:
        symbols = [symbol.upper()]

    print(f"\n[Backfill] 🚀 Starting historical backfill for {symbols}...")
    for sym in symbols:
        try:
            summaries = await pipeline.backfill_company(sym, force=force)
            print(f"[Backfill] Completed {sym}: Processed {len(summaries)} summaries.")
        except Exception as e:
            print(f"[Backfill] Error processing {sym}: {e}")


def main():
    parser = argparse.ArgumentParser(description="Backfill concall transcripts on demand.")
    parser.add_argument("--symbol", "-s", type=str, default="INFY", help="Company NSE symbol (e.g. INFY, TCS, ICICIBANK, MARUTI, SUNPHARMA)")
    parser.add_argument("--all", "-a", action="store_true", help="Backfill all target companies across sectors")
    parser.add_argument("--force", "-f", action="store_true", help="Force re-extraction even if previously seen")
    args = parser.parse_args()

    sym = "ALL" if args.all else args.symbol
    asyncio.run(run_backfill(sym, force=args.force))


if __name__ == "__main__":
    main()
