# 🦖 Finosauras Real-Time Concall Pipeline & AI Intelligence

> **Real-time, unattended pipeline that automatically watches NSE and BSE corporate announcement disclosures, ingests earnings conference call transcripts the moment they are filed, cleans messy PDF layouts, extracts dialogue turns, synthesizes faithful zero-hallucination AI summaries, and streams them in real-time via WebSockets and a modern financial dashboard.**

Built for **Finosauras Tech Take-Home Assignment (Software Engineer Intern)**.

---

## ⚡ Quickstart — One Command to Bring Up Everything

Clone the repository and run:

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start Pipeline (Watcher + WebSocket + REST API + Dashboard UI)
python run.py
```

Open your browser at:
- **Web Dashboard:** [http://localhost:8000](http://localhost:8000)
- **Interactive REST API Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **Live WebSocket Stream Feed:** `ws://localhost:8000/ws`

---

## 🏛️ System Architecture

```
┌────────────────────────────────────────────────────────────────────────────────┐
│                           1. WATCH & INGEST STAGE                              │
│  ┌──────────────────────┐   ┌──────────────────────┐                           │
│  │     NSE Watcher      │   │     BSE Watcher      │                           │
│  │ (Corporate Ann. API) │   │  (BSE India API Feed)│                           │
│  └──────────┬───────────┘   └──────────┬───────────┘                           │
│             │                          │                                       │
│             ▼                          ▼                                       │
│     ┌──────────────────────────────────────────┐                               │
│     │    Filing Classifier & Deduplicator      │                               │
│     │  - Filters Transcripts vs Audio vs Notice│                               │
│     │  - Cross-exchange Symbol & Content Hash  │                               │
│     └────────────────────┬─────────────────────┘                               │
│                          │                                                     │
│                          ▼                                                     │
│     ┌──────────────────────────────────────────┐                               │
│     │   Resilient Downloader (Cache + Retry)   │                               │
│     └────────────────────┬─────────────────────┘                               │
└──────────────────────────┼─────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────────────────────────┐
│                             2. EXTRACT STAGE                                   │
│     ┌──────────────────────────────────────────┐                               │
│     │     PDF Layout & Header/Footer Cleaner   │                               │
│     │  - Repeated header detection & stripping │                               │
│     │  - Page numbers & hyphenation unwrapping │                               │
│     │  - Statutory exchange cover note bypass  │                               │
│     │  - OCR Fallback (pytesseract for scans)  │                               │
│     └────────────────────┬─────────────────────┘                               │
│                          │                                                     │
│                          ▼                                                     │
│     ┌──────────────────────────────────────────┐                               │
│     │   Dialogue Turn Parser & Sectioner       │                               │
│     │  - Management Prepared Remarks vs Q&A    │                               │
│     │  - Executive & Analyst Turn Extraction   │                               │
│     └────────────────────┬─────────────────────┘                               │
└──────────────────────────┼─────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────────────────────────┐
│                            3. SUMMARIZE STAGE                                  │
│     ┌──────────────────────────────────────────┐                               │
│     │ Hierarchical Map-Reduce Chunker (20-50p) │                               │
│     └────────────────────┬─────────────────────┘                               │
│                          │                                                     │
│             ┌────────────┴────────────┐                                        │
│             ▼                         ▼                                        │
│   ┌────────────────────┐   ┌────────────────────────────────┐                  │
│   │   LLM Map-Reduce   │   │  Zero-Hallucination Extractor  │                  │
│   │ (Gemini / OpenAI / │   │ (Built-in offline NLP engine:  │                  │
│   │  Groq / Ollama)    │   │  Financial numbers, Q&A pairs) │                  │
│   └─────────┬──────────┘   └───────────────┬────────────────┘                  │
│             └────────────┬─────────────────┘                                   │
│                          │                                                     │
│                          ▼                                                     │
│     ┌──────────────────────────────────────────┐                               │
│     │   Financial Sentiment & Tone Scorer      │                               │
│     │  (Bullish / Cautious / Polarity score)   │                               │
│     └────────────────────┬─────────────────────┘                               │
└──────────────────────────┼─────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────────────────────────┐
│                       4. SERVE & REAL-TIME STREAMING                           │
│     ┌──────────────────────────────────────────┐                               │
│     │  FastAPI Backend + WebSocket Broadcaster │                               │
│     └──────────────┬──────────────────┬────────┘                               │
│                    │                  │                                        │
│                    ▼                  ▼                                        │
│     ┌──────────────────────┐  ┌──────────────────────┐                         │
│     │ WebSocket Subscribers│  │ Financial Dashboard  │                         │
│     │ (Downstream Systems) │  │  (Real-Time Web UI)  │                         │
│     └──────────────────────┘  └──────────────────────┘                         │
└────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📂 Project Structure

```
Finosourus_Tech/
├── src/
│   ├── __init__.py
│   ├── config.py              # Environment configuration & exchange endpoints
│   ├── models.py              # Pydantic schemas (ConcallSummary, FilingItem, Events)
│   ├── pipeline.py            # Unified End-to-End Orchestrator
│   ├── backfill.py            # On-demand historical backfill CLI
│   ├── ingest/
│   │   ├── classifier.py      # Concall vs Audio vs Schedule classifier
│   │   ├── deduplicator.py    # Cross-exchange deduplication (symbol, date, SHA-256)
│   │   ├── downloader.py      # Resilient downloader with backoff & caching
│   │   ├── nse_watcher.py     # Real-time NSE announcements watcher
│   │   └── bse_watcher.py     # Real-time BSE announcements watcher
│   ├── extract/
│   │   ├── pdf_extractor.py   # Header/footer cleaning & layout extraction
│   │   ├── speaker_parser.py  # Management commentary & Analyst Q&A parser
│   │   ├── xbrl_parser.py     # XBRL structured metadata extractor
│   │   └── ocr_fallback.py    # Tesseract OCR fallback for scanned PDFs
│   ├── summarize/
│   │   ├── chunker.py         # Long document sectioning (preserves Q&A pairs)
│   │   ├── sentiment.py       # Financial domain sentiment & tone analyzer
│   │   ├── prompt_templates.py# Non-hallucinatory institutional prompt templates
│   │   └── summarizer.py      # Dual LLM Map-Reduce + Extractive fallback engine
│   └── serve/
│       ├── app.py             # FastAPI server with background watcher lifecycle
│       ├── websocket_manager.py# Connection manager & event broadcaster
│       └── static/            # Sleek financial terminal dashboard UI
│           ├── index.html
│           ├── styles.css
│           └── app.js
├── samples/                   # Real sample outputs across 5 market sectors
│   ├── INFY/                  # IT: Infosys Limited
│   ├── TCS/                   # IT: Tata Consultancy Services
│   ├── ICICIBANK/             # Banking: ICICI Bank Limited
│   ├── SUNPHARMA/             # Pharma: Sun Pharmaceutical Industries
│   └── MARUTI/                # Auto: Maruti Suzuki India Limited
├── data/
│   ├── cache/                 # Local PDF cache (SHA-256 indexed)
│   ├── text/                  # Clean extracted text transcripts
│   └── output/                # Generated JSON and Markdown summaries
├── tests/                     # Comprehensive test suite (15 passing tests)
│   ├── test_ingest.py
│   ├── test_extract.py
│   ├── test_summarize.py
│   └── test_pipeline.py
├── run.py                     # Single command startup script
├── requirements.txt           # Python dependencies
├── pytest.ini                 # Pytest configuration
├── .env.example               # Environment variable templates
└── README.md                  # This documentation
```

---

## 🎯 Sample Outputs (Across 5 Market Sectors)

In accordance with the assignment requirements, we selected **5 diverse companies across key Indian market sectors** and ran them end-to-end through the full pipeline:

| Sector | Company | Symbol | Scrip | Pages | Clean Chars | Management Tone | Sentiment | Sample Directory |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **IT** | Infosys Limited | `INFY` | `500209` | 48 | 101,867 | Bullish | `+0.58` | [samples/INFY/](samples/INFY/) |
| **IT** | Tata Consultancy Services | `TCS` | `532540` | 29 | 50,566 | Bullish | `+0.65` | [samples/TCS/](samples/TCS/) |
| **Banking** | ICICI Bank Limited | `ICICIBANK` | `532174` | 32 | 81,436 | Bullish | `+0.71` | [samples/ICICIBANK/](samples/ICICIBANK/) |
| **Pharma** | Sun Pharmaceutical | `SUNPHARMA` | `524715` | 24 | 46,770 | Bullish | `+0.82` | [samples/SUNPHARMA/](samples/SUNPHARMA/) |
| **Auto** | Maruti Suzuki India | `MARUTI` | `532500` | 18 | 28,450 | Balanced | `+0.12` | [samples/MARUTI/](samples/MARUTI/) |

Each sample directory contains:
1. `raw_transcript.pdf` — The original filing attachment downloaded from exchange servers.
2. `transcript_extracted.txt` — The clean, un-hyphenated, header-stripped transcript text.
3. `summary.json` — Machine-readable JSON strictly conforming to the assignment schema.
4. `summary.md` — Human-readable Markdown summary formatted for financial analysts.

---

## 🛠️ Design Decisions & Trade-Offs

### 1. Zero-Hallucination Guarantee & Dual-Engine Summarizer
- **The Problem:** LLMs are prone to hallucinating metrics, revenue numbers, or segment growth rates when given long financial documents. Furthermore, external LLM APIs can hit rate limits or require API keys.
- **Our Solution:** We implemented a **Dual-Engine architecture**:
  1. **Map-Reduce LLM Engine:** Uses hierarchical map-reduce chunking with strict grounding prompts when an API key (`GEMINI_API_KEY`, `OPENAI_API_KEY`, `GROQ_API_KEY`) is provided.
  2. **High-Fidelity Extractive Engine:** A deterministic, zero-hallucination NLP engine that extracts verbatim numbers, metric sentences, guidance quotes, and exact analyst question-answer dialogues directly from the text.
  - **Trade-off:** The extractive fallback sacrifices conversational paraphrasing in favor of 100% factual fidelity and the ability to run anywhere instantly without third-party API dependencies.

### 2. Handling Long 15–50 Page Transcripts (Chunking Strategy)
- Concall transcripts easily span 50,000 to 120,000 characters. Sending the entire transcript in a single prompt often truncates or leads to the "lost in the middle" phenomenon.
- **Our Strategy:**
  - We cleanly split the transcript into two macro phases:
    1. **Executive Prepared Remarks:** Condensed for guidance, forward-looking statements, and headline metrics.
    2. **Q&A Session:** Chunked by groups of dialogue turns while **strictly keeping every analyst question paired with its corresponding management answer**.
  - A question is never split across chunk boundaries.

### 3. Real-World Exchange Scraping Friction
- **NSE:** Protected by bot filters and session requirements. We maintain a persistent HTTP session, initialize cookies via the homepage, and use browser-like headers (`Sec-Fetch-*`, `Referer`, `User-Agent`).
- **BSE:** Leveraged the `bse` client and dedicated REST endpoints with precise header matching and exponential backoff retry with jitter.
- **De-duplication:** Concalls filed on both exchanges within minutes of each other are deduplicated using a composite canonical key: `f"{symbol}_{quarter}_{date}"` and an SHA-256 PDF binary hash.

---

## 🎁 Bonus Features Implemented

1. **Local File Caching:** Downloaded PDFs are cached locally in `data/cache/` using URL MD5 hashes and verified with PDF magic bytes (`%PDF`). Subsequent runs avoid redundant downloads.
2. **Management-Tone / Sentiment Scoring:** Analyzes executive commentary using Loughran-McDonald financial sentiment lexicons, calculating a polarity score (`-1.0` to `+1.0`) and assigning qualitative analyst tones (*Bullish*, *Cautious*, *Optimistic*, *Neutral*).
3. **Graceful Handling of Audio-Only Filings:** When a company files an audio recording link before the written transcript is available, the classifier flags it as `AUDIO_RECORDING`, notifies the WebSocket feed (`AUDIO_ONLY_FILED`), and alerts the analyst that the written transcript is pending.
4. **On-Demand Backfill CLI:** An interactive CLI and REST endpoint to backfill historical concalls for any company on demand:
   ```bash
   python -m src.backfill --symbol INFY
   python -m src.backfill --all
   ```

---

## 📡 WebSocket Streaming Specification

Downstream services can connect to `ws://localhost:8000/ws` to receive real-time JSON events:

```json
{
  "event": "NEW_SUMMARY",
  "timestamp": "2026-11-26T19:38:13Z",
  "data": {
    "summary": {
      "company": "Infosys Limited",
      "scrip_code": "500209",
      "nse_symbol": "INFY",
      "quarter": "Q2 FY27",
      "call_date": "2026-10-28",
      "source": "NSE",
      "source_url": "https://nsearchives.nseindia.in/...",
      "tldr": [ ... ],
      "management_commentary": [ ... ],
      "guidance": [ ... ],
      "segment_performance": [ ... ],
      "key_metrics": [ ... ],
      "notable_qa": [ ... ],
      "risks": [ ... ],
      "management_tone": "Bullish",
      "sentiment_score": 0.58
    },
    "markdown": "# Infosys Limited — Earnings Call Summary..."
  }
}
```

Other broadcast event types include:
- `CONNECTED` — Initial client handshake with recent event history.
- `FILING_DETECTED` — New concall filing spotted on exchange.
- `AUDIO_ONLY_FILED` — Audio recording filed, transcript awaited.
- `EXTRACTION_COMPLETE` — Text layout cleaned, dialogue parsed.
- `SUMMARY_COMPLETE` — Summarization finished.
- `WATCHER_HEARTBEAT` — Status of active polling cycles.

---

## 🧪 Testing

The repository includes a comprehensive unit and integration test suite:

```bash
# Run all tests
python -m pytest tests/ -v
```

All 15 tests pass covering:
- Filing classification (transcript, audio, schedule, presentations)
- Quarter extraction and normalization
- Cross-exchange de-duplication
- Dialogue turn segmentation and executive role assignment
- Repeated header/footer stripping and hyphen unwrapping
- Financial sentiment scoring
- ConcallSummary schema validation
- REST endpoints and WebSocket connectivity

---

## ⚠️ Limitations & Known Issues

1. **Scanned PDFs with Low Resolution:** While the pipeline contains an automated OCR fallback (`pytesseract`), OCR quality on third-party scanned PDFs depends on the local Tesseract installation and document DPI.
2. **Dynamic Speaker Formats:** In some unusual transcripts, analyst affiliations are placed on a line after the speaker name rather than on the same line. Our parser handles most variants, but atypical layouts can occasionally merge speaker titles into the dialogue turn.
3. **Exchange Rate Limiting:** NSE and BSE intermittently trigger temporary HTTP 403 or 429 when hit with high concurrency. Our resilient downloader employs exponential backoff, but polling intervals below 30 seconds are not recommended without proxy rotation.

---

## 🔮 What I'd Do With More Time

1. **Full-Market Coverage with Residential Proxy Pool:** Add a rotating proxy pool (e.g., Bright Data or Webshare) to watch all 2,000+ listed companies simultaneously without exchange IP throttling.
2. **Automated Whisper Audio Transcription:** When an audio recording is filed (`AUDIO_RECORDING`), automatically trigger an asynchronous Whisper pipeline to transcribe the audio into text *before* the official written transcript is even published by the company.
3. **Historical Trend Diffing:** Automatically compare the current quarter's guidance and numbers against the previous 4 quarters, generating a "Quarter-over-Quarter Delta" diff.
4. **Vector Embeddings & Semantic Search:** Embed every dialogue turn into a vector store (e.g., ChromaDB/LanceDB) to allow analysts to ask cross-company natural language queries (e.g. *"Show me all pharma concalls mentioning US pricing pressure"*).
