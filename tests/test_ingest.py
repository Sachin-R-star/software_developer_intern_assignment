import pytest
from src.ingest.classifier import FilingClassifier
from src.ingest.deduplicator import Deduplicator
from src.models import FilingType, FilingItem, FilingSource


def test_classifier_transcript():
    ftype, reason = FilingClassifier.classify(
        title="Analysts/Institutional Investor Meet/Con. Call Updates",
        description="Infosys Limited has informed the Exchange regarding 'Earnings Call Transcript'.",
        attachment_filename="SE_filing_Earnings_call_transcript.pdf",
    )
    assert ftype == FilingType.TRANSCRIPT


def test_classifier_audio_only():
    ftype, reason = FilingClassifier.classify(
        title="Earnings Call Audio Recording",
        description="Audio link of earnings call held on October 24, 2026",
        has_audio_flag=True,
    )
    assert ftype == FilingType.AUDIO_RECORDING


def test_classifier_schedule():
    ftype, reason = FilingClassifier.classify(
        title="Intimation of Schedule of Analyst Meet",
        description="Notice is hereby given that the conference call will be held on Nov 10",
    )
    assert ftype == FilingType.MEET_SCHEDULE


def test_extract_quarter():
    assert FilingClassifier.extract_quarter("Infosys Q2 FY27 Earnings Call") == "Q2 FY27"
    assert FilingClassifier.extract_quarter("Tata Motors Q1FY26 Results") == "Q1 FY26"
    assert FilingClassifier.extract_quarter("Unspecified Quarter", fallback_date="2026-10-15") == "Q3 FY27"


def test_deduplicator():
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as tmp:
        dedup = Deduplicator(persistence_file=Path(tmp) / "seen.json")
        item1 = FilingItem(
            id="NSE_12345",
            source=FilingSource.NSE,
            company="Infosys Limited",
            nse_symbol="INFY",
            filing_type=FilingType.TRANSCRIPT,
            filing_date="2026-10-28",
            title="Concall Transcript",
            source_url="http://example.com/test.pdf",
        )
        assert not dedup.is_duplicate_filing(item1, "Q2 FY27")

        dedup.mark_seen(item1, "Q2 FY27", pdf_bytes=b"%PDF-sample")
        assert dedup.is_duplicate_filing(item1, "Q2 FY27")
        assert dedup.is_duplicate_content(b"%PDF-sample")
