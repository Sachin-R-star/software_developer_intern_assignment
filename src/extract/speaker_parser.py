import re
from typing import List, Dict, Tuple, Optional
from pydantic import BaseModel


class DialogueTurn(BaseModel):
    speaker: str
    role: str  # "MODERATOR", "MANAGEMENT", "ANALYST"
    text: str


class TranscriptSections(BaseModel):
    opening_remarks: str = ""
    qa_session: str = ""
    turns: List[DialogueTurn] = []
    detected_executives: List[str] = []
    detected_analysts: List[str] = []


class SpeakerParser:
    """
    Parses unstructured concall transcripts into structured dialogue turns and sections.
    Separates Executive Prepared Remarks from the Q&A Session.
    """

    MODERATOR_CUES = [
        r"^moderator",
        r"^operator",
        r"^conference\s+operator",
    ]

    EXCLUDE_SPEAKERS = {
        "BSE LIMITED",
        "NATIONAL STOCK EXCHANGE OF INDIA LIMITED",
        "NEW YORK STOCK EXCHANGE",
        "TO ALL STOCK EXCHANGES",
        "MEMBERSHIP NO",
        "COMPANY SECRETARY",
        "ENCL",
        "ANNEXURE",
    }

    MANAGEMENT_TITLES = [
        "ceo", "cfo", "md", "managing director", "chairman", "president",
        "executive", "head", "chief executive", "chief financial officer",
        "investor relations", "management",
    ]

    QA_TRANSITION_MARKERS = [
        r"question-and-answer\s+session",
        r"questions\s+and\s+answers",
        r"q&a\s+session",
        r"open\s+the\s+floor\s+for\s+questions",
        r"first\s+question\s+comes\s+from",
        r"take\s+the\s+first\s+question",
        r"question\s+and\s+answer",
    ]

    # Pattern for inline speaker turns: "Speaker Name: Text..." or "Speaker Name (Company): Text..."
    SPEAKER_PATTERN = re.compile(
        r"^(?:(?P<speaker>[A-Z][a-zA-Z\.\s\(\)-]{2,45}?))\s*:\s*(?P<text>.*)$"
    )

    @classmethod
    def is_moderator(cls, name: str) -> bool:
        clean = name.strip().lower()
        return any(re.search(cue, clean) for cue in cls.MODERATOR_CUES)

    @classmethod
    def parse_turns(cls, clean_text: str) -> TranscriptSections:
        """
        Parses clean transcript text into structured dialogue turns and macro sections.
        """
        lines = clean_text.splitlines()
        turns: List[DialogueTurn] = []
        current_speaker: Optional[str] = None
        current_role: str = "MODERATOR"
        current_buffer: List[str] = []

        executives = set()
        analysts = set()

        in_qa_phase = False
        opening_remarks_parts = []
        qa_parts = []

        def flush_turn():
            nonlocal current_speaker, current_role, current_buffer
            if current_speaker and current_buffer:
                turn_text = " ".join(" ".join(current_buffer).split())
                if len(turn_text) > 10:
                    turns.append(
                        DialogueTurn(
                            speaker=current_speaker,
                            role=current_role,
                            text=turn_text,
                        )
                    )
            current_buffer = []

        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue

            # Check for transition into Q&A session
            if not in_qa_phase:
                if any(re.search(marker, line_str, re.IGNORECASE) for marker in cls.QA_TRANSITION_MARKERS):
                    in_qa_phase = True

            # Match standard "Speaker: Text" syntax
            match = cls.SPEAKER_PATTERN.match(line_str)
            if match:
                flush_turn()
                raw_speaker = match.group("speaker").strip()
                initial_text = match.group("text").strip()

                current_speaker = raw_speaker
                if cls.is_moderator(raw_speaker):
                    current_role = "MODERATOR"
                elif not in_qa_phase:
                    current_role = "MANAGEMENT"
                    executives.add(raw_speaker)
                else:
                    # In Q&A phase: check if this speaker was previously an executive
                    if raw_speaker in executives or any(title in raw_speaker.lower() for title in cls.MANAGEMENT_TITLES):
                        current_role = "MANAGEMENT"
                    else:
                        current_role = "ANALYST"
                        analysts.add(raw_speaker)

                if initial_text:
                    current_buffer.append(initial_text)
            else:
                # Check for standalone speaker header line (often seen in Indian concall PDFs):
                # e.g., line 1: "Salil Parekh", line 2: text
                if (
                    len(line_str.split()) in (1, 2, 3, 4)
                    and line_str[0].isupper()
                    and not line_str.endswith((".", ",", ";", "-", "?"))
                    and len(line_str) < 40
                    and not any(c.isdigit() for c in line_str)
                ):
                    # Potential standalone speaker label
                    if line_str.upper() in cls.EXCLUDE_SPEAKERS:
                        continue
                    flush_turn()
                    current_speaker = line_str
                    if cls.is_moderator(line_str):
                        current_role = "MODERATOR"
                    elif not in_qa_phase:
                        current_role = "MANAGEMENT"
                        executives.add(line_str)
                    else:
                        if line_str in executives:
                            current_role = "MANAGEMENT"
                        else:
                            current_role = "ANALYST"
                            analysts.add(line_str)
                else:
                    if current_speaker:
                        current_buffer.append(line_str)
                    else:
                        # Intro text before any speaker
                        if in_qa_phase:
                            qa_parts.append(line_str)
                        else:
                            opening_remarks_parts.append(line_str)

        flush_turn()

        # Build macro sections from turns
        for turn in turns:
            formatted = f"{turn.speaker}: {turn.text}\n\n"
            if turn.role == "MANAGEMENT" and not in_qa_phase:
                opening_remarks_parts.append(formatted)
            elif turn.role in ("ANALYST", "MANAGEMENT", "MODERATOR"):
                qa_parts.append(formatted)

        return TranscriptSections(
            opening_remarks="\n".join(opening_remarks_parts),
            qa_session="\n".join(qa_parts),
            turns=turns,
            detected_executives=list(executives),
            detected_analysts=list(analysts),
        )
