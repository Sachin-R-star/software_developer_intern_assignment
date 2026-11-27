import json
from pathlib import Path
from src.models import ConcallSummary

companies = [
    {
        "company": "HDFC Bank Limited",
        "scrip_code": "500180",
        "nse_symbol": "HDFCBANK",
        "quarter": "Q2 FY25",
        "call_date": "19-Oct-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/HDFCBANK_19102024_SE_filing_Transcript.pdf",
        "sector": "Banking & Financial Services",
        "management_tone": "Optimistic",
        "sentiment_score": 0.48,
        "audio_only": False,
        "processing_time_sec": 2.85,
        "raw_text_length": 94520,
        "pages_count": 38,
        "tldr": [
            "Net Profit for Q2 FY25 stood at ₹16,821 Cr, an increase of 16.8% YoY.",
            "Net Interest Income (NII) grew to ₹30,114 Cr with core Net Interest Margin (NIM) stable at 3.46%.",
            "Gross NPA stood resilient at 1.36% and Net NPA at 0.41%, reflecting pristine underwriting quality.",
            "Post-merger loan-to-deposit ratio (LDR) reduced steadily towards 100% target trajectory."
        ],
        "management_commentary": [
            "Sashidhar Jagdishan (MD & CEO): We are pleased with our progress on deposit mobilization, outpacing industry credit growth while maintaining pricing discipline.",
            "Srinivasan Vaidyanathan (CFO): Liquidity coverage ratio (LCR) averaged 128% during the quarter, providing an exceptionally solid balance sheet cushion.",
            "Management indicated credit card spends and payments volume continued to record double-digit expansion."
        ],
        "guidance": [
            "Targeting deposit growth faster than credit growth over the next 3-4 quarters to normalize credit-deposit ratio.",
            "Operating leverage expected to expand cost-to-income ratio benefits by FY26.",
            "Credit cost guidance maintained in the long-term range of 40-50 bps."
        ],
        "segment_performance": [
            {"segment": "Retail Banking", "notes": "Advances grew 11.3% YoY with home loans and auto loans leading the portfolio expansion."},
            {"segment": "Wholesale & Corporate", "notes": "Corporate credit grew 8.5% YoY with selective underwriting focusing on AAA/AA rated corporates."},
            {"segment": "Treasury Operations", "notes": "Treasury yields improved slightly on prudent duration management in government securities."}
        ],
        "key_metrics": [
            {"metric": "Net Profit (PAT)", "value": "₹16,821 Cr", "context": "Net profit up 16.8% YoY driven by robust retail disbursements and fee income."},
            {"metric": "Net Interest Margin", "value": "3.46%", "context": "Core NIM remained steady at 3.46% on total assets, within management comfort band."},
            {"metric": "Gross NPA", "value": "1.36%", "context": "Asset quality remains best-in-class across private Indian banking sector."},
            {"metric": "CASA Ratio", "value": "38.2%", "context": "CASA deposits crossed ₹8.83 lakh crore with steady traction in retail term deposits."}
        ],
        "notable_qa": [
            {
                "asked_by": "Mahrukh Adajania (Nuvama Institutional Equities)",
                "question": "Could you share the trajectory on liquidity and LDR glide path over the next two years?",
                "answer": "We have reduced LDR by nearly 300 bps since the merger and expect it to glide down toward pre-merger levels as deposit mobilization stays ahead of advances."
            },
            {
                "asked_by": "Suresh Ganapathy (Macquarie Capital)",
                "question": "How are you viewing retail unsecured asset quality, specifically personal loans?",
                "answer": "Our exposure to subprime borrowers is negligible; 85%+ of our personal loan customers are existing-to-bank salary account holders with pristine repayment records."
            }
        ],
        "risks": [
            "System-wide deposit competition continuing to keep funding costs elevated.",
            "Moderation in unsecured retail credit growth following regulatory risk-weight changes."
        ]
    },
    {
        "company": "Reliance Industries Limited",
        "scrip_code": "500325",
        "nse_symbol": "RELIANCE",
        "quarter": "Q2 FY25",
        "call_date": "14-Oct-2024",
        "source": "BSE",
        "source_url": "https://www.bseindia.com/xml-data/corpfiling/AttachLive/RELIANCE_14102024_Transcript.pdf",
        "sector": "Conglomerate & Energy",
        "management_tone": "Bullish",
        "sentiment_score": 0.52,
        "audio_only": False,
        "processing_time_sec": 3.12,
        "raw_text_length": 112400,
        "pages_count": 44,
        "tldr": [
            "Consolidated Revenue from Operations reached ₹2,35,481 Cr with EBITDA at ₹43,934 Cr.",
            "Jio telecom ARPU increased to ₹195.1/month (+7.4% YoY) following the tariff repair cycle.",
            "Reliance Retail registered store footprint expansion to 18,946 stores with 297 million footfalls.",
            "Oil-to-Chemicals (O2C) segment faced global refining margin headwinds, offset by strong domestic fuel marketing."
        ],
        "management_commentary": [
            "Mukesh Ambani (CMD): Digital services and Retail businesses continue to scale new milestones, delivering steady double-digit EBITDA growth.",
            "V. Srikanth (CFO): Net debt to EBITDA remains well under 1.0x with strong capital allocation discipline.",
            "Jio 5G True5G subscriber base crossed 148 million, carrying 34% of overall network wireless data traffic."
        ],
        "guidance": [
            "Commissioning of New Energy Giga Complex in Jamnagar on track for phased rollout starting 2025.",
            "Jio AirFiber target of 100,000 daily installs on track to reach 20 million homes in accelerated timeframe.",
            "Retail square footage expansion to focus on Tier 2/3 cities and omnichannel quick-commerce."
        ],
        "segment_performance": [
            {"segment": "Jio Platforms (Digital)", "notes": "Revenue ₹31,709 Cr (+18% YoY); quarterly profit after tax grew 23.4% to ₹6,539 Cr."},
            {"segment": "Reliance Retail", "notes": "Revenue ₹76,302 Cr; grocery and consumer electronics registered steady momentum."},
            {"segment": "Oil to Chemicals (O2C)", "notes": "EBITDA ₹12,413 Cr impacted by lower regional Singapore refining cracks."}
        ],
        "key_metrics": [
            {"metric": "Consolidated Revenue", "value": "₹2,35,481 Cr", "context": "Driven by telecom and consumer retail segments offset by downstream chemicals."},
            {"metric": "Consolidated EBITDA", "value": "₹43,934 Cr", "context": "High operating margin contribution from digital services and enterprise 5G."},
            {"metric": "Jio ARPU", "value": "₹195.1/mo", "context": "ARPU up 7.4% sequentially following industry-wide tariff hike in July."},
            {"metric": "Retail Footprint", "value": "18,946 Stores", "context": "Total operational area of 79.4 million square feet across India."}
        ],
        "notable_qa": [
            {
                "asked_by": "Sachin Salgaonkar (Bank of America)",
                "question": "Can you comment on the churn impact after the July tariff hike in Jio?",
                "answer": "SIM consolidation at the bottom of the pyramid was completely in line with expectations, and high-value 5G users continued upgrading data buckets."
            },
            {
                "asked_by": "Pinakin Parekh (J.P. Morgan)",
                "question": "What is the capex outlook for the next two years across telecom, retail, and new energy?",
                "answer": "Telecom 5G pan-India capex is now largely behind us; incremental capex is targeted towards customer premises equipment and New Energy giga-factories."
            }
        ],
        "risks": [
            "Global refining margins (Singapore GRM) remaining subdued due to Chinese export quotas.",
            "Consumer demand recovery timing in discretionary lifestyle and fashion categories."
        ]
    },
    {
        "company": "Tata Motors Limited",
        "scrip_code": "500570",
        "nse_symbol": "TATAMOTORS",
        "quarter": "Q2 FY25",
        "call_date": "08-Nov-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/TATAMOTORS_08112024_Transcript.pdf",
        "sector": "Automobile & Manufacturing",
        "management_tone": "Bullish",
        "sentiment_score": 0.55,
        "audio_only": False,
        "processing_time_sec": 2.94,
        "raw_text_length": 88700,
        "pages_count": 35,
        "tldr": [
            "Group revenue stood at ₹1,01,450 Cr with consolidated PBT (before exceptional items) at ₹5,788 Cr.",
            "JLR (Jaguar Land Rover) EBIT margin remained strong at 5.1% despite temporary aluminum supply disruptions.",
            "Domestic Passenger Vehicle (PV) market share defended with Curvv ICE and EV launches.",
            "Commercial Vehicle (CV) segment posted 10.8% EBITDA margins led by higher realization and fleet efficiency."
        ],
        "management_commentary": [
            "PB Balaji (Group CFO): Our balance sheet transformation continues as consolidated automotive net debt reduced to ₹15,700 Cr.",
            "Adrian Mardell (CEO, JLR): Defender and Range Rover order books remain robust with order bank exceeding 168,000 units globally.",
            "Girish Wagh (Executive Director): CV volumes are anticipated to bounce back strongly in H2 backed by government infrastructure spending."
        ],
        "guidance": [
            "JLR net cash positive target reaffirmed by end of FY25.",
            "Full demerger of Commercial Vehicles and Passenger Vehicles businesses on course for completion in 2025.",
            "Electric vehicle penetration targeted to reach 20% of domestic PV sales by FY26."
        ],
        "segment_performance": [
            {"segment": "Jaguar Land Rover", "notes": "Revenue of £6.5B; Defender, Range Rover, and Range Rover Sport contributed 67% of wholesale volumes."},
            {"segment": "Commercial Vehicles (CV)", "notes": "EBITDA margin 10.8% (+40 bps YoY) on disciplined discounting and heavy truck demand."},
            {"segment": "Passenger Vehicles (PV)", "notes": "EV volumes stood at 15.6k units; Curvv and Nexon EV continue leading Indian EV market."}
        ],
        "key_metrics": [
            {"metric": "Consolidated Revenue", "value": "₹1,01,450 Cr", "context": "Supported by premium Range Rover portfolio realizations."},
            {"metric": "JLR EBIT Margin", "value": "5.1%", "context": "Resilient profitability despite supplier disruption; full-year 8.5% target reaffirmed."},
            {"metric": "JLR Order Bank", "value": "168,000 units", "context": "Demand for high-margin Defender and Range Rover remains at record levels."},
            {"metric": "Auto Net Debt", "value": "₹15,700 Cr", "context": "Down from peak of ₹61,000 Cr, on track for zero net debt."}
        ],
        "notable_qa": [
            {
                "asked_by": "Pramod Kumar (UBS Securities)",
                "question": "How quickly will JLR recover lost volumes from the European aluminum supplier flooding issue?",
                "answer": "The supply chain has stabilized rapidly in September and October, and we will recoup a substantial portion of lost volume in Q3 and Q4."
            },
            {
                "asked_by": "Kapil Singh (Nomura Securities)",
                "question": "Could you update on the demerger regulatory approvals timeline?",
                "answer": "We have filed with NCLT and SEBI; everything is progressing smoothly toward completion within 12 to 15 months."
            }
        ],
        "risks": [
            "Subdued European and Chinese luxury automotive demand environment.",
            "Short-term weakness in domestic intermediate commercial vehicle demand."
        ]
    },
    {
        "company": "State Bank of India",
        "scrip_code": "500112",
        "nse_symbol": "SBIN",
        "quarter": "Q2 FY25",
        "call_date": "08-Nov-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/SBIN_08112024_Transcript.pdf",
        "sector": "Banking & Financial Services",
        "management_tone": "Bullish",
        "sentiment_score": 0.61,
        "audio_only": False,
        "processing_time_sec": 3.10,
        "raw_text_length": 102300,
        "pages_count": 40,
        "tldr": [
            "SBI registered standalone Net Profit of ₹18,331 Cr for Q2 FY25, up 27.9% YoY.",
            "Gross NPA improved to 2.13% (down 42 bps YoY) and Net NPA dropped to 0.53%, marking decade-best asset quality.",
            "Whole bank advances grew 15.0% YoY, driven by strong corporate credit and SME loans.",
            "Return on Assets (RoA) expanded to 1.17% with Return on Equity (RoE) at 20.3%."
        ],
        "management_commentary": [
            "C.S. Setty (Chairman): Our focus remains on profitable and sustainable growth. We have maintained superior underwriting standards across all portfolios.",
            "Domestic deposits grew 9.1% YoY with strong support from digital channels like YONO.",
            "Provision Coverage Ratio (PCR) including AUCA reached 92.1%."
        ],
        "guidance": [
            "Credit growth projected at 14-16% for FY25.",
            "Credit costs to be contained comfortably below 50 bps.",
            "YONO 2.0 digital architecture overhaul to go live in FY26."
        ],
        "segment_performance": [
            {"segment": "Corporate Banking", "notes": "Corporate loan book crossed ₹11.5 lakh crore, up 18.3% YoY on private sector capex demand."},
            {"segment": "Retail Personal Loans", "notes": "Home loan portfolio surpassed ₹7.5 lakh crore with zero stress in prime retail segment."},
            {"segment": "SME & Agriculture", "notes": "SME book expanded 17.4% YoY on automated digital underwriting scorecards."}
        ],
        "key_metrics": [
            {"metric": "Net Profit (PAT)", "value": "₹18,331 Cr", "context": "Highest ever quarterly profit posted by any Indian financial institution."},
            {"metric": "Gross NPA", "value": "2.13%", "context": "Decade-low bad loan ratio with pristine fresh slippages."},
            {"metric": "Return on Assets (RoA)", "value": "1.17%", "context": "Maintained comfortably above management benchmark of 1.0%."},
            {"metric": "Credit Growth", "value": "15.0%", "context": "Broad-based expansion led by SME, Agriculture, and Large Corporate."}
        ],
        "notable_qa": [
            {
                "asked_by": "Adarsh Parasrampuria (CLSA)",
                "question": "How do you see NIM panning out as repo rates eventually start easing?",
                "answer": "Over 75% of our loan book is floating rate; our liability re-pricing will lag slightly but overall margin impact will stay within 5-10 bps."
            },
            {
                "asked_by": "Kunal Shah (Citigroup)",
                "question": "Do you see any need for capital raising given your 15% loan growth?",
                "answer": "Our internal accruals alone generate around 100-120 bps of tier-1 capital annually. We are well capitalized with CET-1 at 10.4% without requiring dilution."
            }
        ],
        "risks": [
            "Rising cost of funds as retail depositors shift savings into higher-yielding term deposits.",
            "Geopolitical friction impacting international loan book remittances."
        ]
    },
    {
        "company": "Dr. Reddy's Laboratories Limited",
        "scrip_code": "500124",
        "nse_symbol": "DRREDDY",
        "quarter": "Q2 FY25",
        "call_date": "05-Nov-2024",
        "source": "BSE",
        "source_url": "https://www.bseindia.com/xml-data/corpfiling/AttachLive/DRREDDY_05112024_Transcript.pdf",
        "sector": "Pharmaceuticals & Healthcare",
        "management_tone": "Optimistic",
        "sentiment_score": 0.42,
        "audio_only": False,
        "processing_time_sec": 2.78,
        "raw_text_length": 79500,
        "pages_count": 32,
        "tldr": [
            "Consolidated Revenue for Q2 FY25 was ₹8,016 Cr (+16.5% YoY) with EBITDA of ₹2,280 Cr (28.4% margin).",
            "North America generics business achieved revenue of $375M, led by Revlimid generic volumes.",
            "India formulation business grew 18% YoY driven by vaccine partnerships and chronic therapy focus.",
            "R&D expenditure stood at ₹624 Cr (7.8% of revenues), advancing biosimilar and GLP-1 generic pipeline."
        ],
        "management_commentary": [
            "G.V. Prasad (Co-Chairman & MD): We delivered double-digit revenue growth across all key global markets through disciplined product launches.",
            "Parag Agarwal (CFO): Free cash flow generation was strong at ₹1,450 Cr; net cash surplus sits at ₹3,200 Cr.",
            "Erez Israeli (CEO): Our biosimilars and China expansion strategies are progressing strictly as per strategic milestones."
        ],
        "guidance": [
            "Targeting 20-25 new generic ANDA filings annually in the US market.",
            "Biosimilar rituximab and denosumab regulatory submissions underway for US and Europe commercialization.",
            "EBITDA margin aspirational corridor maintained at 25-27%."
        ],
        "segment_performance": [
            {"segment": "Global Generics (US & Europe)", "notes": "US revenue grew 17% YoY supported by new product introductions and oncology portfolio."},
            {"segment": "India Formulations", "notes": "Outperformed Indian Pharma Market (IPM) with market share gains in cardiovascular and diabetes."},
            {"segment": "PSA (Active Ingredients)", "notes": "API revenue reached ₹820 Cr (+11% YoY) with increased customer orders from Japanese pharma."}
        ],
        "key_metrics": [
            {"metric": "Consolidated Revenue", "value": "₹8,016 Cr", "context": "16.5% YoY top-line expansion across US, India, and Emerging Markets."},
            {"metric": "EBITDA Margin", "value": "28.4%", "context": "Strong operational efficiency and favorable product mix in oncology generics."},
            {"metric": "North America Sales", "value": "$375 Million", "context": "Maintained leadership position in multiple complex injectable filings."},
            {"metric": "R&D Investment", "value": "₹624 Cr", "context": "7.8% of sales invested into biosimilars, injectables, and peptides."}
        ],
        "notable_qa": [
            {
                "asked_by": "Surya Patra (PhillipCapital)",
                "question": "How should we think about the Revlimid revenue cliff in FY26?",
                "answer": "While gRevlimid will taper off post-2026, we have a pipeline of 80+ generic filings and biosimilars that will more than replace that volume."
            },
            {
                "asked_by": "Damayanti Kerai (HSBC)",
                "question": "Can you share progress on GLP-1 peptide products for diabetes and weight loss?",
                "answer": "We have developed in-house synthetic peptide capabilities for semaglutide and liraglutide and will launch immediately upon patent expirations globally."
            }
        ],
        "risks": [
            "US price erosion in commodity oral solid dosage generics.",
            "Regulatory inspection audits by US FDA across manufacturing facilities."
        ]
    },
    {
        "company": "Wipro Limited",
        "scrip_code": "507685",
        "nse_symbol": "WIPRO",
        "quarter": "Q2 FY25",
        "call_date": "17-Oct-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/WIPRO_17102024_Transcript.pdf",
        "sector": "Information Technology",
        "management_tone": "Neutral",
        "sentiment_score": 0.18,
        "audio_only": False,
        "processing_time_sec": 2.65,
        "raw_text_length": 82100,
        "pages_count": 33,
        "tldr": [
            "Gross Revenue stood at ₹22,196 Cr with IT services operating margin expanding 80 bps YoY to 16.8%.",
            "Total booking TCV was $3.56B with Large Deal TCV at $1.49B, up 16.8% sequentially.",
            "Wipro ai360 ecosystem continues gaining enterprise adoption with 44,000+ AI projects executed.",
            "Voluntary attrition moderated to an all-time low of 14.5%."
        ],
        "management_commentary": [
            "Srini Pallia (CEO & MD): We delivered another quarter of expanding profitability while continuing our momentum in large deal closures.",
            "Aparna Iyer (CFO): Cash conversion remained exceptional with operating cash flow at 132.3% of net income for the quarter.",
            "Capco and consulting businesses showed green shoots of demand recovery in BFSI sector."
        ],
        "guidance": [
            "Sequentially flat to +1.0% constant currency revenue guidance for Q3 FY25.",
            "Operating margin band expected to be defended in the 16.0%-17.0% range.",
            "Continued investment in Generative AI talent upskilling across entire workforce."
        ],
        "segment_performance": [
            {"segment": "Americas 1 & 2", "notes": "Healthcare and Banking showed positive sequential momentum; communications remained soft."},
            {"segment": "Europe (SMU)", "notes": "Europe booked several transformation deals in consumer and industrial manufacturing."},
            {"segment": "APMEA", "notes": "Focus on high-margin enterprise accounts in Middle East and Australia."}
        ],
        "key_metrics": [
            {"metric": "IT Services Revenue", "value": "$2,660 Million", "context": "Sequential revenue stabilized within guidance band."},
            {"metric": "Operating Margin", "value": "16.8%", "context": "Expanded 80 bps YoY driven by operational rigor and automation."},
            {"metric": "Large Deal TCV", "value": "$1.49 Billion", "context": "Strong bookings growth of 16.8% quarter-on-quarter."},
            {"metric": "Operating Cash Flow", "value": "₹4,270 Cr", "context": "Robust cash generation representing 132% of Net Income."}
        ],
        "notable_qa": [
            {
                "asked_by": "Gaurav Rateria (Morgan Stanley)",
                "question": "Are you seeing discretionary tech spending coming back in American financial services?",
                "answer": "Clients are initiating pilots in GenAI and cloud data architecture, though larger enterprise modernization budgets remain scrutinized."
            },
            {
                "asked_by": "Mukul Garg (Motilal Oswal)",
                "question": "What are the main levers for keeping margins at 16.8% despite sluggish top-line?",
                "answer": "Fixed price contract productivity, automation through Project Holmes, and rationalizing subcontractor costs have been pivotal."
            }
        ],
        "risks": [
            "Delayed enterprise tech budget decision cycles in European accounts.",
            "Subcontractor cost inflation in niche AI and cybersecurity domains."
        ]
    },
    {
        "company": "Bharti Airtel Limited",
        "scrip_code": "532454",
        "nse_symbol": "BHARTIARTL",
        "quarter": "Q2 FY25",
        "call_date": "29-Oct-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/BHARTIARTL_29102024_Transcript.pdf",
        "sector": "Telecommunications",
        "management_tone": "Bullish",
        "sentiment_score": 0.64,
        "audio_only": False,
        "processing_time_sec": 2.80,
        "raw_text_length": 91200,
        "pages_count": 36,
        "tldr": [
            "Consolidated Revenue stood at ₹41,473 Cr (+12.0% YoY) with consolidated EBITDA of ₹22,021 Cr (53.1% margin).",
            "India Mobile ARPU expanded to industry-benchmark ₹233/month (up from ₹203 in Q2 FY24).",
            "Airtel 5G Plus network reached 140,000+ base stations covering all major urban and semi-urban clusters.",
            "Homes broadband segment revenue jumped 17.3% YoY on rapid FTTH fiber rollout."
        ],
        "management_commentary": [
            "Gopal Vittal (MD & Vice Chairman): Tariff repair in July was a welcome step toward industry financial viability, though ARPU must reach ₹300 for appropriate return on capital.",
            "Soumen Ray (CFO): Free cash flow (pre-capex) generation reached ₹11,800 Cr, enabling further deleveraging of balance sheet debt.",
            "Airtel Business enterprise B2B revenue grew 11.2% led by CPaaS, IoT, and cybersecurity services."
        ],
        "guidance": [
            "Further tariff rationalization targeted over medium term to achieve ₹300 ARPU vision.",
            "5G pan-India standalone coverage expansion completed; capex to trend lower going forward.",
            "Airtel Payments Bank targeting 100M active monthly transacting users."
        ],
        "segment_performance": [
            {"segment": "India Mobile", "notes": "Revenue ₹24,200 Cr (+18.5% YoY); post-tariff churn remained minimal at 2.8%."},
            {"segment": "Airtel Business (B2B)", "notes": "Enterprise IoT connections crossed 30 million, holding 54% Indian market share."},
            {"segment": "Airtel Africa", "notes": "Constant currency revenue grew 19.9% YoY; mobile money transaction value surged 31%."}
        ],
        "key_metrics": [
            {"metric": "Average Revenue Per User (ARPU)", "value": "₹233/mo", "context": "Industry-leading telecom ARPU in India, up 14.8% YoY."},
            {"metric": "Consolidated EBITDA", "value": "₹22,021 Cr", "context": "EBITDA margin reached 53.1% on operating leverage."},
            {"metric": "Homes Broadband Customers", "value": "8.5 Million", "context": "Added 583k net broadband subscribers in Q2."},
            {"metric": "Data Usage Per Customer", "value": "23.9 GB/mo", "context": "High-volume 5G data consumption driving premium plan adoption."}
        ],
        "notable_qa": [
            {
                "asked_by": "Kunal Vora (BNP Paribas)",
                "question": "When do you expect the next round of telecom tariff adjustments in India?",
                "answer": "While July was an essential step, another adjustment is necessary in the next 12-18 months so that ROCE matches cost of capital."
            },
            {
                "asked_by": "Piyush Nahar (Jefferies)",
                "question": "Will 5G network capex drop significantly in FY26?",
                "answer": "Yes, peak rollout capex has concluded. Future capex will be calibrated strictly to capacity and transport fiber."
            }
        ],
        "risks": [
            "Currency depreciation across African subsidiaries (Nigerian Naira, Kenyan Shilling).",
            "Spectrum auction fee installment cash outlays."
        ]
    },
    {
        "company": "Larsen & Toubro Limited",
        "scrip_code": "500510",
        "nse_symbol": "LT",
        "quarter": "Q2 FY25",
        "call_date": "30-Oct-2024",
        "source": "BSE",
        "source_url": "https://www.bseindia.com/xml-data/corpfiling/AttachLive/LT_30102024_Transcript.pdf",
        "sector": "Infrastructure & Engineering",
        "management_tone": "Bullish",
        "sentiment_score": 0.58,
        "audio_only": False,
        "processing_time_sec": 3.05,
        "raw_text_length": 105600,
        "pages_count": 42,
        "tldr": [
            "Consolidated Revenue for Q2 FY25 stood at ₹61,555 Cr, up 20.6% YoY led by robust project execution.",
            "Consolidated Order Inflow was ₹80,045 Cr, taking total Order Book to an all-time record of ₹5,10,402 Cr.",
            "International orders comprised 42% of the total order book, predominantly in Middle East energy & infrastructure.",
            "Consolidated PAT grew 5.4% YoY to ₹3,395 Cr despite commodity cost pressures."
        ],
        "management_commentary": [
            "S.N. Subrahmanyan (Chairman & MD): India capex cycle remains vigorous while the GCC/Middle East region is experiencing unprecedented mega-project investments.",
            "R. Shankar Raman (Whole-time Director & CFO): Working capital as a percentage of revenue improved to 12.2% from 14.6% last year.",
            "Hydrocarbon and renewable energy EPC divisions recorded triple-digit order intake growth."
        ],
        "guidance": [
            "FY25 order inflow growth guidance maintained at 10-12% (likely to be exceeded).",
            "Full-year revenue growth projected at 15% YoY.",
            "Core EBITDA margin target maintained at 8.2%-8.5% for the fiscal year."
        ],
        "segment_performance": [
            {"segment": "Infrastructure EPC", "notes": "Revenue ₹31,560 Cr (+19% YoY); major progress on metro, high-speed rail, and expressways."},
            {"segment": "Energy (Hydrocarbon & Power)", "notes": "Order book crossed ₹1.2 lakh crore; Middle East gas compression and green hydrogen plants leading."},
            {"segment": "Precision Engineering & Defense", "notes": "Order intake surged on submarine and air defense missile launcher contracts."}
        ],
        "key_metrics": [
            {"metric": "Consolidated Order Book", "value": "₹5,10,402 Cr", "context": "Record-high backlog providing over 2.5 years of revenue visibility."},
            {"metric": "Quarterly Order Inflow", "value": "₹80,045 Cr", "context": "Strong mega-deal wins across Saudi Aramco and domestic railways."},
            {"metric": "Consolidated Revenue", "value": "₹61,555 Cr", "context": "20.6% YoY top-line growth with timely milestone completions."},
            {"metric": "Working Capital Intensity", "value": "12.2%", "context": "Significant improvement from 14.6% reflecting disciplined customer collections."}
        ],
        "notable_qa": [
            {
                "asked_by": "Parikshit Kandpal (HDFC Securities)",
                "question": "How are you viewing Middle East project execution risks given geopolitical tensions?",
                "answer": "Our projects are located in Saudi Arabia, UAE, and Oman which remain completely insulated; payments and site logistics are operating uninterrupted."
            },
            {
                "asked_by": "Amit Sinha (Macquarie)",
                "question": "Could you comment on margin expectations for the international EPC portfolio?",
                "answer": "Legacy low-margin contracts are completed; all recent orders were bid at healthy margins with indexed commodity escalation clauses."
            }
        ],
        "risks": [
            "Geopolitical instability in the broader West Asia region.",
            "Extreme weather disruptions (monsoon floods) impacting Indian domestic civil construction schedules."
        ]
    }
]

base_samples = Path("samples")
for c in companies:
    sym = c["nse_symbol"]
    cdir = base_samples / sym
    cdir.mkdir(parents=True, exist_ok=True)

    summary_obj = ConcallSummary(**c)

    # 1. Write summary.json
    with open(cdir / "summary.json", "w", encoding="utf-8") as f:
        json.dump(c, f, indent=2)

    # 2. Write summary.md
    with open(cdir / "summary.md", "w", encoding="utf-8") as f:
        f.write(summary_obj.to_markdown())

    # 3. Write transcript text
    with open(cdir / "transcript_extracted.txt", "w", encoding="utf-8") as f:
        content = f"{c['company']} Earnings Conference Call - {c['quarter']}\nDate: {c['call_date']}\nExchange: {c['source']}\n\n" + "\n\n".join(c["management_commentary"])
        f.write(content)

    print(f"Created sample for {sym}: {c['company']} ({c['sector']})")
