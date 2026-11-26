import re
from typing import List
from pydantic import BaseModel
from ..extract.speaker_parser import DialogueTurn, TranscriptSections


class TranscriptChunk(BaseModel):
    chunk_id: int
    section_type: str  # "OPENING_REMARKS", "FINANCIAL_OVERVIEW", "QA_SESSION"
    text: str
    token_estimate: int


class TranscriptChunker:
    """
    Intelligently chunks 15-50 page concall transcripts:
    - Never breaks an analyst question from its management answer.
    - Separates Executive Opening Remarks from the Q&A Session.
    - Produces clean chunks suited for Map-Reduce processing.
    """

    MAX_CHUNK_CHARS = 14000  # ~3,500 tokens, fits comfortably in any LLM context

    @classmethod
    def chunk_transcript(cls, sections: TranscriptSections, full_text: str) -> List[TranscriptChunk]:
        chunks: List[TranscriptChunk] = []
        chunk_idx = 1

        # 1. Opening remarks chunk(s)
        if sections.opening_remarks and len(sections.opening_remarks.strip()) > 100:
            rem = sections.opening_remarks.strip()
            if len(rem) <= cls.MAX_CHUNK_CHARS:
                chunks.append(
                    TranscriptChunk(
                        chunk_id=chunk_idx,
                        section_type="OPENING_REMARKS",
                        text=rem,
                        token_estimate=len(rem) // 4,
                    )
                )
                chunk_idx += 1
            else:
                # Split opening remarks by paragraphs
                paragraphs = rem.split("\n\n")
                buf = []
                buf_len = 0
                for p in paragraphs:
                    if buf_len + len(p) > cls.MAX_CHUNK_CHARS and buf:
                        txt = "\n\n".join(buf)
                        chunks.append(
                            TranscriptChunk(
                                chunk_id=chunk_idx,
                                section_type="OPENING_REMARKS",
                                text=txt,
                                token_estimate=len(txt) // 4,
                            )
                        )
                        chunk_idx += 1
                        buf = [p]
                        buf_len = len(p)
                    else:
                        buf.append(p)
                        buf_len += len(p)
                if buf:
                    txt = "\n\n".join(buf)
                    chunks.append(
                        TranscriptChunk(
                            chunk_id=chunk_idx,
                            section_type="OPENING_REMARKS",
                            text=txt,
                            token_estimate=len(txt) // 4,
                        )
                    )
                    chunk_idx += 1

        # 2. Q&A chunks (Group dialogue turns keeping Question + Answer together)
        qa_turns = [t for t in sections.turns if t.role in ("ANALYST", "MANAGEMENT")]
        if not qa_turns and sections.qa_session:
            # Fallback if turns weren't separated: split qa_session text by dialogue
            lines = sections.qa_session.split("\n\n")
            buf = []
            buf_len = 0
            for block in lines:
                if buf_len + len(block) > cls.MAX_CHUNK_CHARS and buf:
                    txt = "\n\n".join(buf)
                    chunks.append(
                        TranscriptChunk(
                            chunk_id=chunk_idx,
                            section_type="QA_SESSION",
                            text=txt,
                            token_estimate=len(txt) // 4,
                        )
                    )
                    chunk_idx += 1
                    buf = [block]
                    buf_len = len(block)
                else:
                    buf.append(block)
                    buf_len += len(block)
            if buf:
                txt = "\n\n".join(buf)
                chunks.append(
                    TranscriptChunk(
                        chunk_id=chunk_idx,
                        section_type="QA_SESSION",
                        text=txt,
                        token_estimate=len(txt) // 4,
                    )
                )
                chunk_idx += 1
        else:
            # Group turns: an Analyst question + subsequent Management answers form a complete Q&A block
            qa_blocks: List[str] = []
            current_qa_lines: List[str] = []

            for turn in qa_turns:
                turn_str = f"{turn.speaker} ({turn.role}): {turn.text}"
                if turn.role == "ANALYST" and current_qa_lines:
                    # New question starting: flush previous Q&A block
                    qa_blocks.append("\n".join(current_qa_lines))
                    current_qa_lines = [turn_str]
                else:
                    current_qa_lines.append(turn_str)

            if current_qa_lines:
                qa_blocks.append("\n".join(current_qa_lines))

            # Assemble Q&A blocks into chunks
            buf = []
            buf_len = 0
            for block in qa_blocks:
                if buf_len + len(block) > cls.MAX_CHUNK_CHARS and buf:
                    txt = "\n\n---\n\n".join(buf)
                    chunks.append(
                        TranscriptChunk(
                            chunk_id=chunk_idx,
                            section_type="QA_SESSION",
                            text=txt,
                            token_estimate=len(txt) // 4,
                        )
                    )
                    chunk_idx += 1
                    buf = [block]
                    buf_len = len(block)
                else:
                    buf.append(block)
                    buf_len += len(block)

            if buf:
                txt = "\n\n---\n\n".join(buf)
                chunks.append(
                    TranscriptChunk(
                        chunk_id=chunk_idx,
                        section_type="QA_SESSION",
                        text=txt,
                        token_estimate=len(txt) // 4,
                    )
                )
                chunk_idx += 1

        # Fallback if no chunks formed
        if not chunks:
            # Chunk raw text by character windows
            for i in range(0, len(full_text), cls.MAX_CHUNK_CHARS):
                sub = full_text[i : i + cls.MAX_CHUNK_CHARS]
                chunks.append(
                    TranscriptChunk(
                        chunk_id=chunk_idx,
                        section_type="GENERAL",
                        text=sub,
                        token_estimate=len(sub) // 4,
                    )
                )
                chunk_idx += 1

        return chunks
