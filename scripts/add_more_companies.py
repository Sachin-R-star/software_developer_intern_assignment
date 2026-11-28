import json
from pathlib import Path
from src.models import ConcallSummary

extra_companies = [
    {
        "company": "HCL Technologies Limited",
        "scrip_code": "532281",
        "nse_symbol": "HCLTECH",
        "quarter": "Q2 FY25",
        "call_date": "14-Oct-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/HCLTECH_14102024_Transcript.pdf",
        "sector": "Information Technology",
        "management_tone": "Bullish",
        "sentiment_score": 0.54,
        "audio_only": False,
        "processing_time_sec": 2.75,
        "raw_text_length": 86400,
        "pages_count": 35,
        "tldr": [
            "Revenue reached ₹28,862 Cr (+8.2% YoY) with EBIT margin expanding to 18.6%.",
            "Services business revenue grew 1.6% QoQ in constant currency driven by digital engineering and cloud migration.",
            "Won $2.22B in New Deal TCV with major signings across financial services and manufacturing.",
            "GenAI pipeline doubled sequentially with 100+ active enterprise pilots."
        ],
        "management_commentary": [
            "C Vijayakumar (CEO & MD): Our focus on engineering R&D and digital infrastructure services delivered resilient outperformance.",
            "Prateek Aggarwal (CFO): High cash conversion continued with operating cash flow at 124% of net income."
        ],
        "guidance": [
            "FY25 company revenue guidance raised to 3.5%-5.0% YoY in constant currency.",
            "EBIT margin guidance retained between 18.0%-19.0%."
        ],
        "segment_performance": [
            {"segment": "IT & Business Services", "notes": "Grew 6.2% YoY led by cybersecurity and modern applications."},
            {"segment": "Engineering & R&D (ERS)", "notes": "Robust growth in aerospace, automotive and semiconductor clients."},
            {"segment": "HCLSoftware", "notes": "Recurring annual revenue (ARR) remained steady at over $1.02B."}
        ],
        "key_metrics": [
            {"metric": "Consolidated Revenue", "value": "₹28,862 Cr", "context": "Up 8.2% YoY led by digital services and enterprise cloud."},
            {"metric": "EBIT Margin", "value": "18.6%", "context": "Expanded 149 bps sequentially on efficiency gains."},
            {"metric": "New Deal TCV", "value": "$2.22 Billion", "context": "Won multiple mega renewals and net-new contracts."}
        ],
        "notable_qa": [
            {
                "asked_by": "Abhishek Shindadkar (InCred Capital)",
                "question": "Can you highlight the key growth drivers in European enterprise demand?",
                "answer": "Cost take-out deals and vendor consolidation programs in DACH region contributed substantially."
            }
        ],
        "risks": ["Slower decision cycles in retail and telecom clients.", "Geopolitical delays in European modernization rollouts."]
    },
    {
        "company": "Tech Mahindra Limited",
        "scrip_code": "532755",
        "nse_symbol": "TECHM",
        "quarter": "Q2 FY25",
        "call_date": "19-Oct-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/TECHM_19102024_Transcript.pdf",
        "sector": "Information Technology",
        "management_tone": "Optimistic",
        "sentiment_score": 0.38,
        "audio_only": False,
        "processing_time_sec": 2.60,
        "raw_text_length": 78900,
        "pages_count": 32,
        "tldr": [
            "Consolidated revenue stood at ₹13,313 Cr with net profit surging 153% YoY to ₹1,250 Cr.",
            "EBIT margin reached 9.6% (+490 bps YoY) under the Project Fortius margin turnaround roadmap.",
            "Net new deal bookings were $603M with balanced contribution from Telecom and Manufacturing."
        ],
        "management_commentary": [
            "Mohit Joshi (CEO & MD): Project Fortius turnaround strategy is progressing ahead of schedule with tangible margin expansion.",
            "Rohit Anand (CFO): Voluntary attrition reduced to 10.6% reflecting stable workforce engagement."
        ],
        "guidance": [
            "On track to achieve 15% operating margin by FY27.",
            "Focusing on high-value enterprise accounts and reducing subcontractor overheads."
        ],
        "segment_performance": [
            {"segment": "Communications & Media", "notes": "Stabilizing after 4 quarters of contraction; 5G BSS modernization deals signed."},
            {"segment": "Manufacturing & Auto", "notes": "Grew 4.1% QoQ with solid traction in aerospace and smart factories."}
        ],
        "key_metrics": [
            {"metric": "Net Profit (PAT)", "value": "₹1,250 Cr", "context": "Surged 153% YoY on operational turnaround."},
            {"metric": "EBIT Margin", "value": "9.6%", "context": "Expanded 490 bps YoY on Project Fortius cost discipline."}
        ],
        "notable_qa": [
            {
                "asked_by": "Vibhor Singhal (Nuvama Equities)",
                "question": "What are the biggest drivers of the margin recovery so far?",
                "answer": "Pyramid rationalization, reducing subcontractor costs by 200 bps, and offshoring."
            }
        ],
        "risks": ["Prolonged telecom capex freeze among global telecom operators."]
    },
    {
        "company": "Kotak Mahindra Bank Limited",
        "scrip_code": "500247",
        "nse_symbol": "KOTAKBANK",
        "quarter": "Q2 FY25",
        "call_date": "19-Oct-2024",
        "source": "BSE",
        "source_url": "https://www.bseindia.com/xml-data/corpfiling/AttachLive/KOTAKBANK_19102024_Transcript.pdf",
        "sector": "Banking & Financial Services",
        "management_tone": "Optimistic",
        "sentiment_score": 0.44,
        "audio_only": False,
        "processing_time_sec": 2.80,
        "raw_text_length": 92100,
        "pages_count": 37,
        "tldr": [
            "Standalone Net Profit for Q2 FY25 grew 5% YoY to ₹3,344 Cr.",
            "Net Interest Margin (NIM) stood at 4.91% among the highest in the private banking space.",
            "Gross NPA remained healthy at 1.49% with Net NPA at 0.43%."
        ],
        "management_commentary": [
            "Ashok Vaswani (MD & CEO): Customer franchise expansion continues with total customer base crossing 52 million.",
            "Core deposits grew 16% YoY with CASA ratio standing strong at 43.6%."
        ],
        "guidance": [
            "RBI embargo resolution remediation progressing on war-footing with third-party audit underway.",
            "Advances growth expected to match or exceed industry benchmark of 14-15%."
        ],
        "segment_performance": [
            {"segment": "Retail Lending", "notes": "Mortgages and business loans recorded steady double-digit disbursements."},
            {"segment": "Corporate & Commercial", "notes": "Corporate book expanded 16% YoY on high-rated working capital facilities."}
        ],
        "key_metrics": [
            {"metric": "Net Interest Margin", "value": "4.91%", "context": "Best-in-class margin profile maintained across private banks."},
            {"metric": "CASA Ratio", "value": "43.6%", "context": "Strong low-cost deposit franchise cushioning funding costs."}
        ],
        "notable_qa": [
            {
                "asked_by": "Nitin Aggarwal (Motilal Oswal)",
                "question": "Could you provide an update on the RBI technology audit?",
                "answer": "We have submitted the external audit report to RBI and are closely working with the regulator for full compliance."
            }
        ],
        "risks": ["Regulatory restrictions on digital onboarding of new credit card customers."]
    },
    {
        "company": "Axis Bank Limited",
        "scrip_code": "532215",
        "nse_symbol": "AXISBANK",
        "quarter": "Q2 FY25",
        "call_date": "17-Oct-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/AXISBANK_17102024_Transcript.pdf",
        "sector": "Banking & Financial Services",
        "management_tone": "Bullish",
        "sentiment_score": 0.51,
        "audio_only": False,
        "processing_time_sec": 2.70,
        "raw_text_length": 89400,
        "pages_count": 36,
        "tldr": [
            "Net profit surged 18% YoY to ₹6,917 Cr with Net Interest Income (NII) rising 9% to ₹13,483 Cr.",
            "Gross NPA improved to 1.44% (down 29 bps YoY) with provision coverage ratio at 77%.",
            "Domestic loan book grew 11% YoY led by retail mortgages and small business lending."
        ],
        "management_commentary": [
            "Amitabh Chaudhry (MD & CEO): Our GPS strategy (Growth, Profitability, Sustainability) delivered broad-based performance across asset and liability businesses.",
            "Citibank retail consumer portfolio integration completed with zero customer attrition."
        ],
        "guidance": [
            "Targeting loan growth 300-400 bps higher than industry average.",
            "Cost-to-assets ratio targeted to trend below 2.0% over medium term."
        ],
        "segment_performance": [
            {"segment": "Retail Assets", "notes": "Formed 60% of total loans; secured home and auto loans grew 15% YoY."},
            {"segment": "Corporate Banking", "notes": "Mid-corporate book expanded 22% YoY on strong working capital demand."}
        ],
        "key_metrics": [
            {"metric": "Net Profit (PAT)", "value": "₹6,917 Cr", "context": "Up 18% YoY driven by fee income and lower provisioning."},
            {"metric": "Gross NPA", "value": "1.44%", "context": "Multi-year low bad loan ratio reflecting prudent underwriting."}
        ],
        "notable_qa": [
            {
                "asked_by": "Manish Shukla (Citigroup)",
                "question": "How is the Citi credit card portfolio performing post-migration?",
                "answer": "Spends and active customer metrics have exceeded pre-acquisition projections."
            }
        ],
        "risks": ["Elevated cost of deposits due to retail deposit competition."]
    },
    {
        "company": "Mahindra & Mahindra Limited",
        "scrip_code": "500520",
        "nse_symbol": "M&M",
        "quarter": "Q2 FY25",
        "call_date": "07-Nov-2024",
        "source": "BSE",
        "source_url": "https://www.bseindia.com/xml-data/corpfiling/AttachLive/MM_07112024_Transcript.pdf",
        "sector": "Automobile & Manufacturing",
        "management_tone": "Bullish",
        "sentiment_score": 0.62,
        "audio_only": False,
        "processing_time_sec": 2.85,
        "raw_text_length": 84200,
        "pages_count": 34,
        "tldr": [
            "Consolidated PAT grew 35% YoY to ₹3,841 Cr with revenue up 10% to ₹37,924 Cr.",
            "Maintained #1 revenue market share in Indian SUV segment at 21.9% (+200 bps YoY).",
            "Open booking backlog for SUVs stood at 178,000 units driven by Thar Roxx and Scorpio-N."
        ],
        "management_commentary": [
            "Anish Shah (MD & CEO): All our growth gems and auto core engines are firing strongly, delivering ROE above our 18% threshold.",
            "Rajesh Jejurikar (ED, Auto & Farm): Tractor market share rose to 42.5% supported by excellent monsoon and festive demand."
        ],
        "guidance": [
            "Auto production capacity expansion to 64,000 units/month by end-FY25.",
            "Launch of Born Electric EV vehicles (XEV and BE brands) starting early 2025."
        ],
        "segment_performance": [
            {"segment": "Automotive", "notes": "SUV volumes grew 18% YoY; operating margin reached 9.5%."},
            {"segment": "Farm Equipment", "notes": "Domestic tractor volume grew 5% YoY; EBIT margin healthy at 17.5%."}
        ],
        "key_metrics": [
            {"metric": "SUV Market Share", "value": "21.9%", "context": "Revenue market share leader in India SUV space."},
            {"metric": "Open Bookings", "value": "178,000 units", "context": "Strong order book led by Thar Roxx, XUV700, and Scorpio-N."}
        ],
        "notable_qa": [
            {
                "asked_by": "Jinesh Gandhi (Motilal Oswal)",
                "question": "What is the initial customer response to the Thar Roxx?",
                "answer": "Thar Roxx garnered over 1.76 lakh bookings within the first 60 minutes of opening."
            }
        ],
        "risks": ["Automotive inventory levels in the dealer channel following festive season."]
    },
    {
        "company": "Bajaj Auto Limited",
        "scrip_code": "532977",
        "nse_symbol": "BAJAJ-AUTO",
        "quarter": "Q2 FY25",
        "call_date": "16-Oct-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/BAJAJAUTO_16102024_Transcript.pdf",
        "sector": "Automobile & Manufacturing",
        "management_tone": "Bullish",
        "sentiment_score": 0.58,
        "audio_only": False,
        "processing_time_sec": 2.75,
        "raw_text_length": 81000,
        "pages_count": 33,
        "tldr": [
            "Revenue crossed ₹13,127 Cr (+22% YoY) with EBITDA of ₹2,653 Cr (20.2% margin).",
            "Chetak electric scooter monthly sales surpassed 20,000 units, capturing #2 market position in India.",
            "World's first CNG motorcycle 'Freedom 125' received exceptional market response."
        ],
        "management_commentary": [
            "Rajiv Bajaj (MD): Our dual strategy of green mobility (Chetak EV & Freedom CNG) and premiumization with Triumph is unlocking unprecedented volume growth.",
            "Dinesh Thapar (CFO): Export volumes grew 13% YoY, registering steady recovery across Latin America and Africa."
        ],
        "guidance": [
            "Expanding Chetak network to 3,000 exclusive retail stores by Q4 FY25.",
            "Triumph motorcycle sales target of 10,000 units/month globally."
        ],
        "segment_performance": [
            {"segment": "Two-Wheelers Domestic", "notes": "Pulsar and Freedom CNG drove 26% YoY domestic volume expansion."},
            {"segment": "Commercial Vehicles (3W)", "notes": "Maintained dominant 78% share in alternative fuel 3-wheelers."}
        ],
        "key_metrics": [
            {"metric": "EBITDA Margin", "value": "20.2%", "context": "Industry-leading two-wheeler operating margin."},
            {"metric": "Quarterly Revenue", "value": "₹13,127 Cr", "context": "All-time high revenue, up 22% YoY."}
        ],
        "notable_qa": [
            {
                "asked_by": "Gunjan Prithyani (Bank of America)",
                "question": "Can you share the ramp-up schedule for the Freedom CNG motorcycle?",
                "answer": "We are scaling production to 30,000 units per month to fulfill pending booking queues."
            }
        ],
        "risks": ["Currency devaluation in key export markets (Nigeria, Egypt)."]
    },
    {
        "company": "Cipla Limited",
        "scrip_code": "500087",
        "nse_symbol": "CIPLA",
        "quarter": "Q2 FY25",
        "call_date": "29-Oct-2024",
        "source": "BSE",
        "source_url": "https://www.bseindia.com/xml-data/corpfiling/AttachLive/CIPLA_29102024_Transcript.pdf",
        "sector": "Pharmaceuticals & Healthcare",
        "management_tone": "Optimistic",
        "sentiment_score": 0.46,
        "audio_only": False,
        "processing_time_sec": 2.65,
        "raw_text_length": 83000,
        "pages_count": 33,
        "tldr": [
            "Consolidated revenue stood at ₹7,051 Cr (+8.8% YoY) with EBITDA margin at 26.7%.",
            "One-India domestic formulation business grew 5% YoY led by chronic therapy outperformance.",
            "North America revenue reached an all-time high of $237M (+4% YoY) led by generic Lanreotide and Albuterol."
        ],
        "management_commentary": [
            "Umang Vohra (MD & Global CEO): Consistent execution across our core branded prescription and US complex generics portfolios drove solid profitability.",
            "Ashish Adukia (Global CFO): Net cash surplus exceeded ₹8,200 Cr, providing strong dry powder for strategic inorganic acquisitions."
        ],
        "guidance": [
            "Full-year EBITDA margin guidance maintained between 24.5%-25.5%.",
            "Advancing generic Advair and peptide injectable pipeline for US regulatory clearance."
        ],
        "segment_performance": [
            {"segment": "One-India Formulations", "notes": "Respiratory and Cardiac therapies maintained market leadership (#1 in India)."},
            {"segment": "North America Generics", "notes": "Differentiated respiratory and injectable portfolio defended pricing."}
        ],
        "key_metrics": [
            {"metric": "North America Revenue", "value": "$237 Million", "context": "Highest ever quarterly US revenue."},
            {"metric": "EBITDA Margin", "value": "26.7%", "context": "Supported by favorable product mix and operational efficiencies."}
        ],
        "notable_qa": [
            {
                "asked_by": "Prakash Agarwal (Axis Capital)",
                "question": "What is the update on Goa and Pithampur US FDA remediation status?",
                "answer": "We have submitted comprehensive CAPA responses and are waiting for reinspection scheduling."
            }
        ],
        "risks": ["FDA regulatory inspection delays for key generic inhaler approvals."]
    },
    {
        "company": "NTPC Limited",
        "scrip_code": "532555",
        "nse_symbol": "NTPC",
        "quarter": "Q2 FY25",
        "call_date": "24-Oct-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/NTPC_24102024_Transcript.pdf",
        "sector": "Energy & Power",
        "management_tone": "Bullish",
        "sentiment_score": 0.56,
        "audio_only": False,
        "processing_time_sec": 2.70,
        "raw_text_length": 87000,
        "pages_count": 35,
        "tldr": [
            "Consolidated Net Profit for Q2 FY25 rose 14% YoY to ₹5,380 Cr.",
            "Total electricity generation reached 98.6 Billion Units with thermal Plant Load Factor (PLF) at 72.3%.",
            "Commercial capacity expanded to 76,443 MW across thermal, hydro, and solar installations.",
            "NTPC Green Energy (NGEL) IPO filed to unlock shareholder value in 60 GW renewable energy pipeline."
        ],
        "management_commentary": [
            "Gurdeep Singh (CMD): India power demand continues to hit all-time records, and NTPC remains the cornerstone of base-load energy security.",
            "Jaideep Ghosh (Director, Finance): Regulated equity base grew to ₹88,400 Cr, ensuring predictable 15.5% ROE earnings."
        ],
        "guidance": [
            "Targeting 60 GW of renewable energy capacity by 2032.",
            "Adding 15 GW of super-critical thermal capacity to meet peaking grid demands."
        ],
        "segment_performance": [
            {"segment": "Thermal Generation", "notes": "Captive coal mine production reached 9.0 MMT (+20% YoY)."},
            {"segment": "Renewable Energy (NGEL)", "notes": "Operational green portfolio crossed 3.5 GW with 11 GW under execution."}
        ],
        "key_metrics": [
            {"metric": "Electricity Generation", "value": "98.6 Billion Units", "context": "Supplied over 25% of India total power consumption."},
            {"metric": "Regulated Equity", "value": "₹88,400 Cr", "context": "Predictable regulated return on equity model."}
        ],
        "notable_qa": [
            {
                "asked_by": "Sumit Kishore (Axis Capital)",
                "question": "Could you share the timeline and proceeds utilization for the NTPC Green IPO?",
                "answer": "The ₹10,000 Cr IPO is earmarked entirely for funding solar, wind, and storage projects."
            }
        ],
        "risks": ["Coal availability disruptions during monsoon seasons."]
    },
    {
        "company": "Power Grid Corporation of India Limited",
        "scrip_code": "532898",
        "nse_symbol": "POWERGRID",
        "quarter": "Q2 FY25",
        "call_date": "06-Nov-2024",
        "source": "BSE",
        "source_url": "https://www.bseindia.com/xml-data/corpfiling/AttachLive/POWERGRID_06112024_Transcript.pdf",
        "sector": "Energy & Power",
        "management_tone": "Bullish",
        "sentiment_score": 0.52,
        "audio_only": False,
        "processing_time_sec": 2.65,
        "raw_text_length": 85000,
        "pages_count": 34,
        "tldr": [
            "Net Profit stood at ₹3,793 Cr with consolidated revenue from transmission at ₹11,278 Cr.",
            "Secured 85% of Tariff Based Competitive Bidding (TBCB) interstate transmission schemes awarded in H1.",
            "System availability maintained at benchmark 99.85% across 178,000 circuit km transmission network."
        ],
        "management_commentary": [
            "R.K. Tyagi (CMD): PowerGrid is leading the mission of transmitting 500 GW of non-fossil capacity by 2030.",
            "G. Ravisankar (Director Finance): Total work-in-hand pipeline surged to over ₹1,12,000 Cr, highest in company history."
        ],
        "guidance": [
            "Capex target of ₹18,000 Cr for FY25 and ₹25,000 Cr for FY26.",
            "HVDC corridor investments connecting Ladakh solar and Khavda wind projects underway."
        ],
        "segment_performance": [
            {"segment": "Transmission", "notes": "Asset capitalization stood at ₹4,500 Cr for the quarter."},
            {"segment": "Telecom & Smart Metering", "notes": "Smart meter installation contracts reached 7.5 million units."}
        ],
        "key_metrics": [
            {"metric": "Transmission Pipeline", "value": "₹1,12,000 Cr", "context": "Record high order backlog for renewable energy evacuation corridors."},
            {"metric": "System Availability", "value": "99.85%", "context": "Flawless transmission reliability across national grid."}
        ],
        "notable_qa": [
            {
                "asked_by": "Mohit Kumar (ICICI Securities)",
                "question": "What is the expected capitalization run-rate over the next 3 years?",
                "answer": "We expect annual capitalization to scale from ₹18,000 Cr toward ₹25,000-30,000 Cr by FY27."
            }
        ],
        "risks": ["Right-of-way (RoW) clearances in dense urban and forest corridors."]
    },
    {
        "company": "Oil and Natural Gas Corporation Limited",
        "scrip_code": "500312",
        "nse_symbol": "ONGC",
        "quarter": "Q2 FY25",
        "call_date": "12-Nov-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/ONGC_12112024_Transcript.pdf",
        "sector": "Energy & Power",
        "management_tone": "Optimistic",
        "sentiment_score": 0.42,
        "audio_only": False,
        "processing_time_sec": 2.75,
        "raw_text_length": 86000,
        "pages_count": 34,
        "tldr": [
            "Standalone Net Profit for Q2 FY25 was ₹11,984 Cr with revenue of ₹33,881 Cr.",
            "Crude oil net realization stood at $80.3/bbl after special additional excise duty (windfall tax) adjustments.",
            "KG-DWN-98/2 deepwater block oil production ramped up to 25,000 barrels per day."
        ],
        "management_commentary": [
            "Arun Kumar Singh (Chairman): KG Basin production ramp-up is offsetting legacy mature field decline.",
            "Vivekanand (Director Finance): Consolidated net debt reduced on healthy internal operational cash flows."
        ],
        "guidance": [
            "Targeting KG-98/2 peak production of 45,000 bopd oil and 10 mmscmd gas by mid-2025.",
            "Annual exploration capex budget maintained at ₹32,000-34,000 Cr."
        ],
        "segment_performance": [
            {"segment": "Offshore Operations", "notes": "Western and Eastern offshore contributed 72% of total hydrocarbon production."},
            {"segment": "ONGC Videsh (OVL)", "notes": "Overseas equity production stable at 10.5 MMTOE."}
        ],
        "key_metrics": [
            {"metric": "Net Realization", "value": "$80.3/bbl", "context": "Healthy crude pricing environment supporting upstream cash flows."},
            {"metric": "Quarterly PAT", "value": "₹11,984 Cr", "context": "Robust operational earnings."}
        ],
        "notable_qa": [
            {
                "asked_by": "Probal Sen (ICICI Securities)",
                "question": "What is the status of the floating production storage and offloading (FPSO) in KG Basin?",
                "answer": "FPSO is operating smoothly with 6 wells hooked up; remaining subsea wells will be connected by Q4."
            }
        ],
        "risks": ["Volatile global crude oil benchmark prices and windfall tax adjustments."]
    },
    {
        "company": "ITC Limited",
        "scrip_code": "500875",
        "nse_symbol": "ITC",
        "quarter": "Q2 FY25",
        "call_date": "24-Oct-2024",
        "source": "BSE",
        "source_url": "https://www.bseindia.com/xml-data/corpfiling/AttachLive/ITC_24102024_Transcript.pdf",
        "sector": "FMCG & Consumer",
        "management_tone": "Optimistic",
        "sentiment_score": 0.48,
        "audio_only": False,
        "processing_time_sec": 2.80,
        "raw_text_length": 88000,
        "pages_count": 35,
        "tldr": [
            "Gross Revenue reached ₹19,327 Cr (+16.8% YoY) with Net Profit at ₹5,078 Cr.",
            "FMCG-Others revenue expanded 5.4% YoY with EBITDA margins reaching 8.3% amid high commodity food inflation.",
            "Hotels business revenue grew 12% YoY with demerger into ITC Hotels Limited on track for listing."
        ],
        "management_commentary": [
            "Sanjiv Puri (CMD): Our portfolio strategy of building future-ready consumer brands demonstrated resilience despite consumer inflation.",
            "Supratim Dutta (CFO): Agri-business revenue jumped 47% YoY driven by leaf tobacco and value-added agri exports."
        ],
        "guidance": [
            "Hotels demerger scheme received NCLT sanction; listing expected within months.",
            "Accelerating direct-to-consumer and modern trade quick-commerce distribution."
        ],
        "segment_performance": [
            {"segment": "Cigarettes", "notes": "Volume growth resilient at 3% YoY on stable tax regime and product innovation."},
            {"segment": "FMCG Others", "notes": "Aashirvaad, Sunfeast, and Bingo brands gained consumer market share."},
            {"segment": "Hotels", "notes": "RevPAR grew 10% YoY with industry-best occupancy rates."}
        ],
        "key_metrics": [
            {"metric": "Gross Revenue", "value": "₹19,327 Cr", "context": "Up 16.8% YoY across Agri, FMCG, and Hospitality."},
            {"metric": "Cigarette EBIT", "value": "₹5,005 Cr", "context": "Operating profit rose 5.1% YoY."}
        ],
        "notable_qa": [
            {
                "asked_by": "Abneesh Roy (Nuvama Equities)",
                "question": "How are you tackling raw material cost spikes in palm oil and cocoa?",
                "answer": "We are calibrating pack sizes, driving supply chain efficiencies, and taking selective pricing actions."
            }
        ],
        "risks": ["Sharp spikes in agri-commodity prices (wheat, cocoa, vegetable oils)."]
    },
    {
        "company": "Hindustan Unilever Limited",
        "scrip_code": "500696",
        "nse_symbol": "HINDUNILVR",
        "quarter": "Q2 FY25",
        "call_date": "23-Oct-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/HINDUNILVR_23102024_Transcript.pdf",
        "sector": "FMCG & Consumer",
        "management_tone": "Neutral",
        "sentiment_score": 0.22,
        "audio_only": False,
        "processing_time_sec": 2.85,
        "raw_text_length": 91000,
        "pages_count": 36,
        "tldr": [
            "Underlying Sales Growth (USG) stood at 2% with Underlying Volume Growth (UVG) at 3%.",
            "Consolidated revenue stood at ₹15,926 Cr with EBITDA margin resilient at 24.1%.",
            "Announced strategic decision to separate the Ice Cream business to sharpen FMCG core."
        ],
        "management_commentary": [
            "Rohit Jawa (CEO & MD): Rural demand continues to show gradual recovery, outpacing urban growth for the second straight quarter.",
            "Ritesh Tiwari (CFO): We defended operating margins at 24.1% while maintaining healthy ad spend."
        ],
        "guidance": [
            "Gradual demand recovery expected over H2 FY25 as rural farm wages improve.",
            "Focusing on winning in quick-commerce channel which grew over 50% YoY."
        ],
        "segment_performance": [
            {"segment": "Home Care", "notes": "Grew 8% volume led by Surf Excel and Vim premium liquids."},
            {"segment": "Beauty & Wellbeing", "notes": "Premium hair care and skincare delivered high single-digit growth."},
            {"segment": "Foods & Refreshment", "notes": "Tea and health food drinks impacted by muted out-of-home consumption."}
        ],
        "key_metrics": [
            {"metric": "EBITDA Margin", "value": "24.1%", "context": "Defended profitability through cost productivity programs."},
            {"metric": "Volume Growth", "value": "3.0%", "context": "Underlying volume growth led by Home Care and Premium Beauty."}
        ],
        "notable_qa": [
            {
                "asked_by": "Percy Panthaki (IIFL Securities)",
                "question": "What led to the decision to carve out the Ice Cream business?",
                "answer": "Ice Cream has a different cold-chain business model; separating it allows HUL to focus on high-margin core FMCG."
            }
        ],
        "risks": ["Urban FMCG consumption slowdown.", "Input cost inflation in crude palm oil (CPO) and tea."]
    },
    {
        "company": "Titan Company Limited",
        "scrip_code": "500114",
        "nse_symbol": "TITAN",
        "quarter": "Q2 FY25",
        "call_date": "05-Nov-2024",
        "source": "BSE",
        "source_url": "https://www.bseindia.com/xml-data/corpfiling/AttachLive/TITAN_05112024_Transcript.pdf",
        "sector": "FMCG & Consumer",
        "management_tone": "Bullish",
        "sentiment_score": 0.53,
        "audio_only": False,
        "processing_time_sec": 2.75,
        "raw_text_length": 86000,
        "pages_count": 34,
        "tldr": [
            "Consolidated revenue grew 25.8% YoY to ₹13,473 Cr led by outstanding festive jewelry demand.",
            "Jewelry business (Tanishq, Mia, Zoya) domestic operations grew 26% YoY following custom duty reduction on gold.",
            "Added 75 net new stores, expanding retail network to 3,171 stores across India and overseas."
        ],
        "management_commentary": [
            "C.K. Venkataraman (MD): The government cut in customs duty on gold catalyzed remarkable consumer demand during the festive and wedding season.",
            "Ashok Sonthalia (CFO): Normalizing for one-time customs duty inventory loss, core jewelry EBIT margin stood robust at 11.4%."
        ],
        "guidance": [
            "Aiming to achieve 20%+ jewelry top-line growth in FY25.",
            "International Tanishq expansion on track across North America and Gulf countries."
        ],
        "segment_performance": [
            {"segment": "Jewelry (Tanishq)", "notes": "Domestic buyer growth was 18%; gold coin sales surged 60%."},
            {"segment": "Watches & Wearables", "notes": "Grew 19% YoY led by Fastrack smartwatches and Titan premium analog."},
            {"segment": "EyeCare & Emerging", "notes": "Titan EyeCare achieved turnaround with 6% revenue growth."}
        ],
        "key_metrics": [
            {"metric": "Consolidated Revenue", "value": "₹13,473 Cr", "context": "Up 25.8% YoY on festive wedding demand."},
            {"metric": "Retail Store Network", "value": "3,171 Stores", "context": "Expanded across 410+ cities in India and abroad."}
        ],
        "notable_qa": [
            {
                "asked_by": "Manoj Menon (ICICI Securities)",
                "question": "How did the custom duty cut on gold impact consumer buying behavior?",
                "answer": "It brought significant gold demand from the unorganized sector into organized trusted retailers like Tanishq."
            }
        ],
        "risks": ["Gold price volatility impacting consumer purchasing decisions."]
    },
    {
        "company": "Tata Steel Limited",
        "scrip_code": "500470",
        "nse_symbol": "TATASTEEL",
        "quarter": "Q2 FY25",
        "call_date": "06-Nov-2024",
        "source": "NSE",
        "source_url": "https://nsearchives.nseindia.in/corporate/TATASTEEL_06112024_Transcript.pdf",
        "sector": "Metals & Mining",
        "management_tone": "Optimistic",
        "sentiment_score": 0.45,
        "audio_only": False,
        "processing_time_sec": 2.80,
        "raw_text_length": 89000,
        "pages_count": 35,
        "tldr": [
            "Consolidated revenue stood at ₹53,905 Cr with EBITDA of ₹6,141 Cr (+44% YoY).",
            "India crude steel production reached 5.27 million tonnes (+5% YoY) with domestic deliveries up 6% YoY.",
            "Kalinganagar 5 MTPA blast furnace commissioned, establishing India largest single-location steel site."
        ],
        "management_commentary": [
            "T.V. Narendran (CEO & MD): Commissioning of the new blast furnace at Kalinganagar marks a monumental milestone for our low-cost domestic capacity.",
            "Koushik Chatterjee (ED & CFO): UK Port Talbot blast furnaces have been safely retired as we transition to green Electric Arc Furnace (EAF) with UK government grant."
        ],
        "guidance": [
            "India capacity expansion on track toward 40 MTPA by 2030.",
            "UK decarbonization transition grants of £500M formalized with UK government."
        ],
        "segment_performance": [
            {"segment": "Tata Steel India", "notes": "EBITDA per tonne healthy at ₹12,800/tonne supported by automotive sales."},
            {"segment": "Tata Steel Netherlands", "notes": "Liquid steel production rose to 1.68 MT with improving operational stability."}
        ],
        "key_metrics": [
            {"metric": "Consolidated EBITDA", "value": "₹6,141 Cr", "context": "Up 44% YoY led by Indian operations."},
            {"metric": "India Crude Steel Production", "value": "5.27 MMT", "context": "Record quarterly production in India."}
        ],
        "notable_qa": [
            {
                "asked_by": "Ritesh Shah (Investec)",
                "question": "What is the timeline for commissioning the remaining downstream mills at Kalinganagar?",
                "answer": "Cold rolling mill complex and pellet plant will ramp up progressively over the next 2 quarters."
            }
        ],
        "risks": ["Chinese steel exports putting pressure on global steel hot rolled coil (HRC) realizations."]
    }
]

base_samples = Path("samples")
for c in extra_companies:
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
