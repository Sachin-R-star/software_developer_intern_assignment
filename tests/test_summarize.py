import pytest
from src.summarize.sentiment import FinancialSentimentAnalyzer
from src.summarize.chunker import TranscriptChunker
from src.summarize.summarizer import ExtractiveSummarizer
from src.extract.pdf_extractor import ExtractedTranscript
from src.extract.speaker_parser import TranscriptSections, DialogueTurn
from src.models import FilingItem, FilingType, FilingSource


def test_sentiment_analyzer():
    bullish_text = "We saw robust growth, margin expansion, strong deal wins, and record revenues."
    res = FinancialSentimentAnalyzer.analyze_tone(bullish_text)
    assert res["tone"] == "Bullish"
    assert res["sentiment_score"] > 0.3

    cautious_text = "We faced severe headwinds, macro uncertainty, client deferrals, and margin pressure."
    res_cautious = FinancialSentimentAnalyzer.analyze_tone(cautious_text)
    assert "Cautious" in res_cautious["tone"] or "Bearish" in res_cautious["tone"]
    assert res_cautious["sentiment_score"] < 0


def test_extractive_summarizer_schema():
    filing = FilingItem(
        id="TEST_001",
        source=FilingSource.NSE,
        company="Acme Corp",
        nse_symbol="ACME",
        scrip_code="500999",
        filing_type=FilingType.TRANSCRIPT,
        filing_date="2026-10-25",
        title="Earnings Call Transcript",
        source_url="http://example.com/acme.pdf",
    )
    sections = TranscriptSections(
        opening_remarks="Management: Revenue grew 12% YoY to ₹5,000 Cr. EBITDA margin expanded to 22%. We expect solid growth next quarter.",
        qa_session="Analyst: What about international expansion? Management: We are expanding in North America.",
        turns=[
            DialogueTurn(speaker="Management", role="MANAGEMENT", text="Revenue grew 12% YoY to ₹5,000 Cr. We expect solid growth next quarter."),
            DialogueTurn(speaker="Analyst", role="ANALYST", text="What about international expansion?"),
            DialogueTurn(speaker="Management", role="MANAGEMENT", text="We are expanding in North America."),
        ],
    )
    extracted = ExtractedTranscript(
        clean_text=sections.opening_remarks + "\n\n" + sections.qa_session,
        page_count=10,
        char_count=500,
        sections=sections,
    )

    summary = ExtractiveSummarizer.summarize(filing, extracted, "Q2 FY27", start_time=0.0)

    # Verify all required schema fields
    assert summary.company == "Acme Corp"
    assert summary.nse_symbol == "ACME"
    assert summary.scrip_code == "500999"
    assert summary.quarter == "Q2 FY27"
    assert len(summary.tldr) >= 1
    assert len(summary.management_commentary) >= 1
    assert len(summary.guidance) >= 1
    assert len(summary.key_metrics) >= 1
    assert len(summary.notable_qa) >= 1
    assert len(summary.risks) >= 1

    # Verify Markdown generation
    md = summary.to_markdown()
    assert "# Acme Corp — Earnings Conference Call Summary" in md
    assert "## ⚡ 20-Second TL;DR" in md
    assert "## 📊 Key Metrics & Financial Performance" in md
