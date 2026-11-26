import re
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from collections import Counter
import pypdf
from pydantic import BaseModel
from .speaker_parser import SpeakerParser, TranscriptSections
from .ocr_fallback import OCRExtractor


class ExtractedTranscript(BaseModel):
    clean_text: str
    page_count: int
    char_count: int
    sections: TranscriptSections
    is_ocr_fallback: bool = False
    cleaned_headers: List[str] = []


class PDFExtractor:
    """
    Cleans messy earnings concall PDFs:
    - Strips repeated headers and footers
    - Removes page numbers ('Page X of Y', '- 12 -')
    - Unwraps hyphenated line breaks
    - Skips statutory cover letter intimations to BSE/NSE
    - Normalizes whitespace and speaker tags
    - OCR fallback for scanned PDFs
    """

    def __init__(self):
        self.ocr_extractor = OCRExtractor()

    def _strip_page_numbers(self, text: str) -> str:
        patterns = [
            r"^\s*page\s+\d+\s+of\s+\d+\s*$",
            r"^\s*page\s+\d+\s*$",
            r"^\s*-\s*\d+\s*-\s*$",
            r"^\s*\[\s*\d+\s*\]\s*$",
            r"^\s*\d+\s*$",
            r"^\s*external document © \d{4}.*$",
            r"^\s*transcript -? \w+.*page \d+.*$",
        ]
        lines = []
        for line in text.splitlines():
            clean = line.strip().lower()
            if any(re.match(p, clean) for p in patterns):
                continue
            lines.append(line)
        return "\n".join(lines)

    def _unwrap_hyphenation(self, text: str) -> str:
        # Replace word-breaking hyphens at line endings: e.g. "compa-\nny" -> "company"
        return re.sub(r"(\b[a-zA-Z]+)-\n([a-zA-Z]+\b)", r"\1\2", text)

    def _detect_repeated_headers_footers(self, page_lines: List[List[str]]) -> List[str]:
        """
        Detects lines appearing repeatedly in top 3 or bottom 3 lines across pages.
        """
        top_candidates = []
        bottom_candidates = []

        total_pages = len(page_lines)
        if total_pages < 3:
            return []

        for lines in page_lines:
            non_empty = [l.strip() for l in lines if l.strip()]
            if non_empty:
                top_candidates.extend(non_empty[:3])
                bottom_candidates.extend(non_empty[-3:])

        top_counts = Counter(top_candidates)
        bottom_counts = Counter(bottom_candidates)

        repeated = []
        threshold = max(2, int(total_pages * 0.35))

        for line, count in (top_counts + bottom_counts).items():
            if count >= threshold and len(line) > 4:
                # Do not remove common short greetings or section titles
                if not re.match(r"^(moderator|operator|management):?$", line.lower()):
                    repeated.append(line)

        return repeated

    def extract_from_pdf(self, pdf_path: Path) -> ExtractedTranscript:
        """
        Extracts and cleans full concall transcript from a PDF file.
        """
        raw_pages_text = []
        page_lines = []

        try:
            reader = pypdf.PdfReader(str(pdf_path))
            total_pages = len(reader.pages)

            for idx, page in enumerate(reader.pages):
                try:
                    txt = page.extract_text() or ""
                except Exception:
                    txt = ""
                raw_pages_text.append(txt)
                page_lines.append(txt.splitlines())

        except Exception as e:
            print(f"[PDFExtractor] Failed reading PDF with pypdf: {e}")
            total_pages = 0

        # Check if PDF appears to be a scanned image (very low text per page)
        total_extracted_chars = sum(len(p) for p in raw_pages_text)
        is_scanned = total_pages > 0 and (total_extracted_chars / total_pages < 150)

        if is_scanned and self.ocr_extractor.is_available:
            print(f"[PDFExtractor] Low char count ({total_extracted_chars} chars across {total_pages} pages). Triggering OCR fallback...")
            ocr_text = self.ocr_extractor.extract_text_from_images(pdf_path)
            sections = SpeakerParser.parse_turns(ocr_text)
            return ExtractedTranscript(
                clean_text=ocr_text,
                page_count=total_pages,
                char_count=len(ocr_text),
                sections=sections,
                is_ocr_fallback=True,
                cleaned_headers=[],
            )

        # Detect and strip repeated header/footer boilerplate
        repeated_lines = self._detect_repeated_headers_footers(page_lines)
        repeated_set = set(repeated_lines)

        cleaned_pages = []
        # Check if page 1 or 2 is a statutory cover letter to BSE/NSE
        start_idx = 0
        if len(raw_pages_text) > 2:
            p0 = raw_pages_text[0].lower()
            if ("to all stock exchanges" in p0 or "bse limited" in p0 or "national stock exchange" in p0 or "dear sir/madam" in p0) and "transcript of" in p0:
                # Page 1 is a statutory filing cover note; actual transcript begins on page 2
                start_idx = 1

        for p_idx in range(start_idx, len(raw_pages_text)):
            lines = raw_pages_text[p_idx].splitlines()
            filtered = []
            for line in lines:
                l_str = line.strip()
                if l_str in repeated_set:
                    continue
                filtered.append(line)

            page_content = "\n".join(filtered)
            page_content = self._strip_page_numbers(page_content)
            page_content = self._unwrap_hyphenation(page_content)
            cleaned_pages.append(page_content)

        full_clean_text = "\n\n".join(cleaned_pages)
        # Normalize excessive whitespace
        full_clean_text = re.sub(r"\n{3,}", "\n\n", full_clean_text)

        # Parse speaker dialogue and sections
        sections = SpeakerParser.parse_turns(full_clean_text)

        return ExtractedTranscript(
            clean_text=full_clean_text,
            page_count=total_pages,
            char_count=len(full_clean_text),
            sections=sections,
            is_ocr_fallback=False,
            cleaned_headers=repeated_lines,
        )
