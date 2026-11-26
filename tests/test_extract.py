import pytest
from src.extract.speaker_parser import SpeakerParser
from src.extract.pdf_extractor import PDFExtractor
from src.extract.xbrl_parser import XBRLParser


def test_speaker_parser_turns():
    sample_text = """
    Moderator: Welcome to the Q2 Earnings Call.
    Salil Parekh: Thank you. We are pleased to report strong revenue growth this quarter.
    Question-and-Answer Session
    Sandeep Shah: Could you provide more color on the margin expansion trajectory?
    Nilanjan Roy: Yes Sandeep, our operational efficiencies drove 50 bps improvement.
    """
    sections = SpeakerParser.parse_turns(sample_text)
    assert len(sections.turns) >= 3
    assert any(t.role == "MODERATOR" for t in sections.turns)
    assert any(t.role == "MANAGEMENT" for t in sections.turns)
    assert any(t.role == "ANALYST" for t in sections.turns)


def test_pdf_extractor_cleaning():
    extractor = PDFExtractor()
    assert extractor._unwrap_hyphenation("transfor-\nmation") == "transformation"

    text_with_page = "Line 1\nPage 4 of 28\nLine 2\n- 5 -\nLine 3"
    cleaned = extractor._strip_page_numbers(text_with_page)
    assert "Page 4 of 28" not in cleaned
    assert "- 5 -" not in cleaned
    assert "Line 1" in cleaned


def test_xbrl_parser():
    xml = """
    <xbrl>
        <NameOfTheCompany>Infosys Limited</NameOfTheCompany>
        <ScripCode>500209</ScripCode>
        <Symbol>INFY</Symbol>
        <Quarter>Q2 FY27</Quarter>
    </xbrl>
    """
    meta = XBRLParser.parse_xbrl_text(xml)
    assert meta.get("company") == "Infosys Limited"
    assert meta.get("scrip_code") == "500209"
    assert meta.get("nse_symbol") == "INFY"
