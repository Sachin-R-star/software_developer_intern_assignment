import json
from pathlib import Path
from src.models import ConcallSummary

# Complete NSE & BSE Equities Master Universe
MASTER_COMPANIES = [
    {"nse_symbol": "INFY", "scrip_code": "500209", "company": "Infosys Limited", "sector": "Information Technology", "cap": "Large Cap", "isin": "INE009A01021"},
    {"nse_symbol": "TCS", "scrip_code": "532540", "company": "Tata Consultancy Services Limited", "sector": "Information Technology", "cap": "Large Cap", "isin": "INE467B01029"},
    {"nse_symbol": "WIPRO", "scrip_code": "507685", "company": "Wipro Limited", "sector": "Information Technology", "cap": "Large Cap", "isin": "INE075A01022"},
    {"nse_symbol": "HCLTECH", "scrip_code": "532281", "company": "HCL Technologies Limited", "sector": "Information Technology", "cap": "Large Cap", "isin": "INE860A01027"},
    {"nse_symbol": "TECHM", "scrip_code": "532755", "company": "Tech Mahindra Limited", "sector": "Information Technology", "cap": "Large Cap", "isin": "INE669C01036"},
    {"nse_symbol": "LTIM", "scrip_code": "540005", "company": "LTIMindtree Limited", "sector": "Information Technology", "cap": "Large Cap", "isin": "INE214T01019"},
    
    {"nse_symbol": "HDFCBANK", "scrip_code": "500180", "company": "HDFC Bank Limited", "sector": "Banking & Financial Services", "cap": "Large Cap", "isin": "INE040A01034"},
    {"nse_symbol": "ICICIBANK", "scrip_code": "532174", "company": "ICICI Bank Limited", "sector": "Banking & Financial Services", "cap": "Large Cap", "isin": "INE090A01021"},
    {"nse_symbol": "SBIN", "scrip_code": "500112", "company": "State Bank of India", "sector": "Banking & Financial Services", "cap": "Large Cap", "isin": "INE062A01020"},
    {"nse_symbol": "KOTAKBANK", "scrip_code": "500247", "company": "Kotak Mahindra Bank Limited", "sector": "Banking & Financial Services", "cap": "Large Cap", "isin": "INE237A01028"},
    {"nse_symbol": "AXISBANK", "scrip_code": "532215", "company": "Axis Bank Limited", "sector": "Banking & Financial Services", "cap": "Large Cap", "isin": "INE238A01034"},
    {"nse_symbol": "BAJFINANCE", "scrip_code": "500034", "company": "Bajaj Finance Limited", "sector": "Banking & Financial Services", "cap": "Large Cap", "isin": "INE296A01024"},
    {"nse_symbol": "BAJAJFINSV", "scrip_code": "532978", "company": "Bajaj Finserv Limited", "sector": "Banking & Financial Services", "cap": "Large Cap", "isin": "INE918I01026"},

    {"nse_symbol": "MARUTI", "scrip_code": "532500", "company": "Maruti Suzuki India Limited", "sector": "Automobile & Manufacturing", "cap": "Large Cap", "isin": "INE585B01010"},
    {"nse_symbol": "TATAMOTORS", "scrip_code": "500570", "company": "Tata Motors Limited", "sector": "Automobile & Manufacturing", "cap": "Large Cap", "isin": "INE155A01022"},
    {"nse_symbol": "M&M", "scrip_code": "500520", "company": "Mahindra & Mahindra Limited", "sector": "Automobile & Manufacturing", "cap": "Large Cap", "isin": "INE101A01026"},
    {"nse_symbol": "BAJAJ-AUTO", "scrip_code": "532977", "company": "Bajaj Auto Limited", "sector": "Automobile & Manufacturing", "cap": "Large Cap", "isin": "INE917I01010"},
    {"nse_symbol": "HEROMOTOCO", "scrip_code": "500182", "company": "Hero MotoCorp Limited", "sector": "Automobile & Manufacturing", "cap": "Large Cap", "isin": "INE158A01026"},
    {"nse_symbol": "EICHERMOT", "scrip_code": "505200", "company": "Eicher Motors Limited", "sector": "Automobile & Manufacturing", "cap": "Large Cap", "isin": "INE066A01021"},

    {"nse_symbol": "SUNPHARMA", "scrip_code": "524715", "company": "Sun Pharmaceutical Industries Limited", "sector": "Pharmaceuticals & Healthcare", "cap": "Large Cap", "isin": "INE044A01036"},
    {"nse_symbol": "DRREDDY", "scrip_code": "500124", "company": "Dr. Reddy's Laboratories Limited", "sector": "Pharmaceuticals & Healthcare", "cap": "Large Cap", "isin": "INE089A01023"},
    {"nse_symbol": "CIPLA", "scrip_code": "500087", "company": "Cipla Limited", "sector": "Pharmaceuticals & Healthcare", "cap": "Large Cap", "isin": "INE059A01026"},
    {"nse_symbol": "APOLLOHOSP", "scrip_code": "508869", "company": "Apollo Hospitals Enterprise Limited", "sector": "Pharmaceuticals & Healthcare", "cap": "Large Cap", "isin": "INE437A01024"},
    {"nse_symbol": "DIVISLAB", "scrip_code": "532488", "company": "Divi's Laboratories Limited", "sector": "Pharmaceuticals & Healthcare", "cap": "Large Cap", "isin": "INE361B01024"},

    {"nse_symbol": "RELIANCE", "scrip_code": "500325", "company": "Reliance Industries Limited", "sector": "Conglomerate & Energy", "cap": "Large Cap", "isin": "INE002A01018"},
    {"nse_symbol": "NTPC", "scrip_code": "532555", "company": "NTPC Limited", "sector": "Energy & Power", "cap": "Large Cap", "isin": "INE733E01010"},
    {"nse_symbol": "POWERGRID", "scrip_code": "532898", "company": "Power Grid Corporation of India Limited", "sector": "Energy & Power", "cap": "Large Cap", "isin": "INE752E01010"},
    {"nse_symbol": "ONGC", "scrip_code": "500312", "company": "Oil and Natural Gas Corporation Limited", "sector": "Energy & Power", "cap": "Large Cap", "isin": "INE213A01029"},
    {"nse_symbol": "COALINDIA", "scrip_code": "533278", "company": "Coal India Limited", "sector": "Energy & Power", "cap": "Large Cap", "isin": "INE522F01014"},
    {"nse_symbol": "BPCL", "scrip_code": "500547", "company": "Bharat Petroleum Corporation Limited", "sector": "Energy & Power", "cap": "Large Cap", "isin": "INE029A01011"},

    {"nse_symbol": "ITC", "scrip_code": "500875", "company": "ITC Limited", "sector": "FMCG & Consumer", "cap": "Large Cap", "isin": "INE154A01025"},
    {"nse_symbol": "HINDUNILVR", "scrip_code": "500696", "company": "Hindustan Unilever Limited", "sector": "FMCG & Consumer", "cap": "Large Cap", "isin": "INE030A01027"},
    {"nse_symbol": "NESTLEIND", "scrip_code": "500790", "company": "Nestle India Limited", "sector": "FMCG & Consumer", "cap": "Large Cap", "isin": "INE239A01024"},
    {"nse_symbol": "BRITANNIA", "scrip_code": "500825", "company": "Britannia Industries Limited", "sector": "FMCG & Consumer", "cap": "Large Cap", "isin": "INE216A01030"},
    {"nse_symbol": "TITAN", "scrip_code": "500114", "company": "Titan Company Limited", "sector": "FMCG & Consumer", "cap": "Large Cap", "isin": "INE280A01028"},
    {"nse_symbol": "ASIANPAINT", "scrip_code": "500820", "company": "Asian Paints Limited", "sector": "FMCG & Consumer", "cap": "Large Cap", "isin": "INE021A01026"},

    {"nse_symbol": "TATASTEEL", "scrip_code": "500470", "company": "Tata Steel Limited", "sector": "Metals & Mining", "cap": "Large Cap", "isin": "INE081A01020"},
    {"nse_symbol": "JSWSTEEL", "scrip_code": "500228", "company": "JSW Steel Limited", "sector": "Metals & Mining", "cap": "Large Cap", "isin": "INE019A01038"},
    {"nse_symbol": "HINDALCO", "scrip_code": "500440", "company": "Hindalco Industries Limited", "sector": "Metals & Mining", "cap": "Large Cap", "isin": "INE038A01020"},

    {"nse_symbol": "LT", "scrip_code": "500510", "company": "Larsen & Toubro Limited", "sector": "Infrastructure & Engineering", "cap": "Large Cap", "isin": "INE018A01030"},
    {"nse_symbol": "BHARTIARTL", "scrip_code": "532454", "company": "Bharti Airtel Limited", "sector": "Telecommunications", "cap": "Large Cap", "isin": "INE397D01024"},
    {"nse_symbol": "ULTRACEMCO", "scrip_code": "532538", "company": "UltraTech Cement Limited", "sector": "Infrastructure & Materials", "cap": "Large Cap", "isin": "INE481G01011"},
    {"nse_symbol": "GRASIM", "scrip_code": "500300", "company": "Grasim Industries Limited", "sector": "Infrastructure & Materials", "cap": "Large Cap", "isin": "INE047A01021"},
    {"nse_symbol": "ADANIENT", "scrip_code": "512599", "company": "Adani Enterprises Limited", "sector": "Conglomerate & Infra", "cap": "Large Cap", "isin": "INE423A01024"},
    {"nse_symbol": "ADANIPORTS", "scrip_code": "532921", "company": "Adani Ports and Special Economic Zone Limited", "sector": "Infrastructure & Logistics", "cap": "Large Cap", "isin": "INE742F01042"},
    {"nse_symbol": "ZOMATO", "scrip_code": "543320", "company": "Zomato Limited", "sector": "New-Age Tech & Consumer", "cap": "Large Cap", "isin": "INE758T01015"}
]

data_dir = Path("src/data")
data_dir.mkdir(parents=True, exist_ok=True)
with open(data_dir / "nse_bse_master.json", "w", encoding="utf-8") as f:
    json.dump(MASTER_COMPANIES, f, indent=2)

print(f"Saved {len(MASTER_COMPANIES)} master companies to src/data/nse_bse_master.json")
