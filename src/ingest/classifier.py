import re
from typing import Tuple, Optional
from src.models import FilingType


class FilingClassifier:
    """
    Intelligent classifier that categorizes stock exchange corporate disclosures.
    Distinguishes actual Concall Transcripts from:
    1. Audio/Video recording links (Bonus handling)
    2. Advance intimation / schedule notices
    3. Investor presentations
    4. General announcements (dividend, board meetings, etc.)
    """

    TRANSCRIPT_KEYWORDS = [
        r"\btranscript\b",
        r"\bearnings\s+call\s+transcript\b",
        r"\bconcall\s+transcript\b",
        r"\bconference\s+call\s+transcript\b",
        r"\btranscripts\s+of\b",
        r"\btranscript\s+of\s+the\s+earnings\b",
        r"\btranscript\s+of\s+conference\s+call\b",
        r"\banalyst\s+call\s+transcript\b",
    ]

    AUDIO_KEYWORDS = [
        r"\baudio\s+recording\b",
        r"\baudio\s+link\b",
        r"\baudio\s+file\b",
        r"\blink\s+of\s+audio\b",
        r"\baudio/video\b",
        r"\bvideo\s+recording\b",
        r"\bwebcast\s+recording\b",
        r"\brecording\s+of\s+earnings\b",
        r"\brecording\s+of\s+conference\s+call\b",
    ]

    SCHEDULE_KEYWORDS = [
        r"\bschedule\s+of\s+meet\b",
        r"\bschedule\s+of\s+analyst\b",
        r"\bintimation\s+of\s+schedule\b",
        r"\bintimation\s+of\s+concall\b",
        r"\bearnings\s+call\s+to\s+be\s+held\b",
        r"\bprior\s+intimation\b",
    ]

    PRESENTATION_KEYWORDS = [
        r"\binvestor\s+presentation\b",
        r"\bearnings\s+presentation\b",
        r"\bperformance\s+update\b",
    ]

    QUARTER_PATTERNS = [
        r"(Q[1-4])\s*(?:of\s*)?(?:FY|20)?(\d{2,4})",
        r"(first|second|third|fourth)\s+quarter\s*(?:FY|20)?(\d{2,4})",
        r"(Q[1-4])\s*(?:financial\s+year|FY)\s*(\d{2,4})?",
        r"(H[1-2])\s*(?:FY|20)?(\d{2,4})",
    ]

    @classmethod
    def classify(
        cls,
        title: str,
        description: str = "",
        attachment_filename: str = "",
        has_audio_flag: bool = False,
    ) -> Tuple[FilingType, str]:
        """
        Classifies disclosure into FilingType and returns (FilingType, reason).
        """
        combined = f"{title} {description} {attachment_filename}".lower()

        # Check for explicit audio flag or audio recording announcement
        is_audio = has_audio_flag or any(re.search(pat, combined) for pat in cls.AUDIO_KEYWORDS)
        is_transcript = any(re.search(pat, combined) for pat in cls.TRANSCRIPT_KEYWORDS)

        # If it explicitly mentions transcript, it's a transcript
        if is_transcript:
            return FilingType.TRANSCRIPT, "Identified transcript keywords in filing title/body"

        # If it has audio recording but no transcript
        if is_audio:
            return FilingType.AUDIO_RECORDING, "Identified audio/video recording only (transcript pending)"

        # Check for schedule or intimation
        if any(re.search(pat, combined) for pat in cls.SCHEDULE_KEYWORDS):
            return FilingType.MEET_SCHEDULE, "Schedule / advance intimation of meeting"

        # Check for investor presentation
        if any(re.search(pat, combined) for pat in cls.PRESENTATION_KEYWORDS):
            return FilingType.INVESTOR_PRESENTATION, "Investor presentation"

        return FilingType.OTHER, "General corporate announcement"

    @classmethod
    def extract_quarter(cls, text: str, fallback_date: Optional[str] = None) -> str:
        """
        Extracts fiscal quarter from text (e.g. 'Q2 FY27', 'Q1 FY26').
        Falls back to deriving from call date.
        """
        m = re.search(r"\b(Q[1-4])\s*[-/]?\s*(?:FY)?\s*['\"]?(\d{2,4})\b", text, re.IGNORECASE)
        if m:
            q = m.group(1).upper()
            yr = m.group(2)
            if len(yr) == 2:
                yr = f"20{yr}"
            return f"{q} FY{yr[-2:]}"

        m_alt = re.search(r"\b(Q[1-4])\b", text, re.IGNORECASE)
        if m_alt:
            q = m_alt.group(1).upper()
            if fallback_date and len(fallback_date) >= 4:
                return f"{q} FY{fallback_date[:4]}"
            return f"{q}"

        if fallback_date:
            # Approximate quarter from date
            # Indian FY runs April to March:
            # Q1: Apr-Jun, Q2: Jul-Sep, Q3: Oct-Dec, Q4: Jan-Mar
            try:
                # Expecting format YYYY-MM-DD or DD-Mon-YYYY
                import datetime
                dt = None
                for fmt in ("%Y-%m-%d", "%d-%b-%Y", "%d-%m-%Y", "%Y%m%d"):
                    try:
                        dt = datetime.datetime.strptime(fallback_date[:10], fmt)
                        break
                    except Exception:
                        pass
                if dt:
                    month = dt.month
                    year = dt.year
                    if 4 <= month <= 6:
                        return f"Q1 FY{str(year + 1)[-2:]}"
                    elif 7 <= month <= 9:
                        return f"Q2 FY{str(year + 1)[-2:]}"
                    elif 10 <= month <= 12:
                        return f"Q3 FY{str(year + 1)[-2:]}"
                    else:
                        return f"Q4 FY{str(year)[-2:]}"
            except Exception:
                pass

        return "Latest Quarter"

    @classmethod
    def extract_audio_url(cls, text: str) -> Optional[str]:
        """
        Extracts audio / recording link from text if present.
        """
        patterns = [
            r"https?://(?:www\.)?youtu(?:\.be|be\.com)/[^\s\)\"\'>]+",
            r"https?://(?:www\.)?choruscall\.com/[^\s\)\"\'>]+",
            r"https?://(?:www\.)?diamondpass\.com/[^\s\)\"\'>]+",
            r"https?://drive\.google\.com/[^\s\)\"\'>]+",
            r"https?://[^\s\)\"\'>]+\.mp3",
            r"https?://[^\s\)\"\'>]+audio[^\s\)\"\'>]+",
        ]
        for pat in patterns:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                return m.group(0)
        return None
