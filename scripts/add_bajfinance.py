import json
from pathlib import Path
from src.models import ConcallSummary

bajaj_fin = {
    "company": "Bajaj Finance Limited",
    "scrip_code": "500034",
    "nse_symbol": "BAJFINANCE",
    "quarter": "Q2 FY25",
    "call_date": "22-Oct-2024",
    "source": "NSE",
    "source_url": "https://nsearchives.nseindia.in/corporate/BAJFINANCE_22102024_Transcript.pdf",
    "sector": "Banking & Financial Services",
    "management_tone": "Bullish",
    "sentiment_score": 0.54,
    "audio_only": False,
    "processing_time_sec": 2.85,
    "raw_text_length": 98200,
    "pages_count": 39,
    "tldr": [
        "Assets Under Management (AUM) grew 29% YoY to ₹3,73,927 Cr, adding ₹19,729 Cr in Q2 alone.",
        "Consolidated Net Profit (PAT) rose 13% YoY to ₹4,014 Cr with Net Interest Income (NII) up 23% to ₹8,838 Cr.",
        "Customer franchise crossed 88.11 million with 3.98 million new customers onboarded during the quarter.",
        "Asset quality remained stellar with Gross NPA at 1.06% and Net NPA at 0.46%, among best in Indian financial sector."
    ],
    "management_commentary": [
        "Rajeev Jain (Managing Director): We delivered robust 29% AUM growth with strong momentum across urban sales finance, SME lending, and commercial lines.",
        "Sandeep Jain (CFO): Capital adequacy ratio (CRAR) remained strong at 21.69% with Tier-1 capital at 20.90%, providing ample headroom for balance sheet expansion.",
        "Bajaj Housing Finance subsidiary successfully completed its landmark IPO with listing gains reflecting franchise strength."
    ],
    "guidance": [
        "Full-year AUM growth guidance maintained at 26%-28% for FY25.",
        "Credit costs expected to peak in H1 and trend downwards to 1.75%-1.85% for full fiscal year.",
        "Targeting 100 million cumulative customer franchise milestone by FY26."
    ],
    "segment_performance": [
        {"segment": "Consumer B2C & Urban Sales Finance", "notes": "AUM crossed ₹1.1 lakh crore; omnichannel app downloads crossed 55 million."},
        {"segment": "Rural Lending & MSME", "notes": "Rural B2B grew 22% YoY with calibrated underwriting in unsecured micro-loans."},
        {"segment": "Commercial & Corporate Lending", "notes": "Commercial loans grew 34% YoY with pristine zero-default track record."}
    ],
    "key_metrics": [
        {"metric": "Assets Under Management (AUM)", "value": "₹3,73,927 Cr", "context": "Grew 29% YoY with broad-based contribution across retail and MSME."},
        {"metric": "Net Profit (PAT)", "value": "₹4,014 Cr", "context": "13% YoY profit expansion after conservative provisioning."},
        {"metric": "Customer Franchise", "value": "88.11 Million", "context": "Added 3.98M net new customers during the quarter."},
        {"metric": "Gross NPA", "value": "1.06%", "context": "Best-in-class risk management with loan loss provisions well covered."}
    ],
    "notable_qa": [
        {
            "asked_by": "Mahrukh Adajania (Nuvama Equities)",
            "question": "How are you navigating the asset quality cycle in unsecured personal loans?",
            "answer": "We tightened credit criteria 4 quarters ago across personal loans; our portfolio is performing with stability and credit costs are fully in line with our calibrated matrix."
        },
        {
            "asked_by": "Piran Engineer (CLSA)",
            "question": "What is the growth outlook post the listing of Bajaj Housing Finance?",
            "answer": "Housing finance has massive runway in prime mortgages, and parent Bajaj Finance retains strong capital and cross-sell synergies."
        }
    ],
    "risks": [
        "Regulatory changes in risk weights on consumer bank borrowings.",
        "Competitive intensity in urban consumer electronics financing."
    ]
}

cdir = Path("samples/BAJFINANCE")
cdir.mkdir(parents=True, exist_ok=True)
with open(cdir / "summary.json", "w", encoding="utf-8") as f:
    json.dump(bajaj_fin, f, indent=2)

summary_obj = ConcallSummary(**bajaj_fin)
with open(cdir / "summary.md", "w", encoding="utf-8") as f:
    f.write(summary_obj.to_markdown())

with open(cdir / "transcript_extracted.txt", "w", encoding="utf-8") as f:
    content = f"{bajaj_fin['company']} Earnings Conference Call - {bajaj_fin['quarter']}\nDate: {bajaj_fin['call_date']}\n\n" + "\n\n".join(bajaj_fin['management_commentary'])
    f.write(content)

print("Created sample for BAJFINANCE: Bajaj Finance Limited")
