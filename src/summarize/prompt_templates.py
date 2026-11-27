import json

MAP_CHUNK_PROMPT = """You are a senior financial analyst analyzing an Indian corporate earnings conference call ("concall").
Your objective is to extract qualitative and quantitative signals with ZERO HALLUCINATION.

Strict Grounding Rules:
1. Ground every claim directly in the transcript excerpt below.
2. If a specific figure, metric, or segment is not mentioned in this text, DO NOT invent or assume it.
3. Keep exact figures, currency denominations (INR, Cr, Lakh, %, bps), and quarters as stated by management.

Extract the following in JSON:
{{
  "key_metrics": [
    {{"metric": "Name of metric (e.g. Revenue, EBITDA Margin, Order Book, Volume)", "value": "Exact value as stated", "context": "Context or comparison YoY/QoQ"}}
  ],
  "guidance": ["Forward looking statement, annual/quarterly target, or capex expectation"],
  "segment_performance": [
    {{"segment": "Name of vertical/business unit", "notes": "Specific commentary or growth rate reported"}}
  ],
  "notable_qa": [
    {{"question": "Sharp question asked by analyst", "answer": "Management's direct answer", "asked_by": "Name of analyst or firm if stated, otherwise 'Analyst'"}}
  ],
  "risks": ["Specific macro, client, wage, raw material, supply chain, or regulatory risk mentioned"]
}}

Transcript Excerpt:
\"\"\"
{chunk_text}
\"\"\"
"""


REDUCE_SYNTHESIS_PROMPT = """You are a Principal FinTech Research Analyst at Finosauras Tech.
Synthesize the extracted section insights into an institutional-grade, faithful earnings concall summary.

Company: {company}
Quarter: {quarter}
Call Date: {call_date}

Aggregated Extraction Insights:
\"\"\"
{aggregated_insights}
\"\"\"

Requirements:
1. TL;DR: 3 to 5 concise bullet points that a hedge fund manager or equity analyst can read in 20 seconds.
2. Management Commentary: 4 to 6 key strategic highlights and tone from executive leadership.
3. Guidance: Forward-looking targets, margin corridor, revenue expectations, or capex plans.
4. Key Metrics: De-duplicate and present the most critical financial numbers (Revenue, PAT, Margins, Deal wins, Volume).
5. Segment Performance: Clear vertical/divisional breakdown.
6. Notable Q&A: 3 to 5 of the sharpest, most insightful analyst interactions.
7. Risks: Explicit risks, challenges, or cost headwinds flagged during the call.
8. Absolutely NO hallucination or ungrounded claims.

Return ONLY a valid JSON object matching this exact schema:
{{
  "company": "{company}",
  "scrip_code": "{scrip_code}",
  "nse_symbol": "{nse_symbol}",
  "quarter": "{quarter}",
  "call_date": "{call_date}",
  "source": "{source}",
  "source_url": "{source_url}",
  "tldr": [
    "string",
    "string",
    "string"
  ],
  "management_commentary": [
    "string",
    "string"
  ],
  "guidance": [
    "string"
  ],
  "segment_performance": [
    {{"segment": "string", "notes": "string"}}
  ],
  "key_metrics": [
    {{"metric": "string", "value": "string", "context": "string"}}
  ],
  "notable_qa": [
    {{"question": "string", "answer": "string", "asked_by": "string"}}
  ],
  "risks": [
    "string"
  ]
}}
"""
