import re
from typing import Dict, Any, Optional
from bs4 import BeautifulSoup


class XBRLParser:
    """
    Parses XBRL disclosures for structured metadata (company name, scrip code, event date, quarter).
    Handles both standard XML tags and Indian exchange XBRL namespaces.
    """

    @classmethod
    def parse_xbrl_text(cls, xml_text: str) -> Dict[str, Any]:
        metadata: Dict[str, Any] = {}
        if not xml_text:
            return metadata

        try:
            # Use built-in html.parser which handles XML/HTML tags without requiring external lxml binary
            soup = BeautifulSoup(xml_text, "html.parser")

            # Common Indian Exchange XBRL tags
            field_mappings = {
                "company": [
                    "EntityRegistrantName",
                    "NameOfTheCompany",
                    "CompanyName",
                    "Company",
                ],
                "scrip_code": [
                    "ScripCode",
                    "SecurityCode",
                    "BseCode",
                ],
                "nse_symbol": [
                    "Symbol",
                    "NseSymbol",
                    "SecuritySymbol",
                ],
                "quarter": [
                    "PeriodOfReport",
                    "Quarter",
                    "FinancialPeriod",
                ],
                "call_date": [
                    "DateOfEvent",
                    "DateOfMeeting",
                    "AnnouncementDate",
                    "Date",
                ],
                "isin": [
                    "ISIN",
                    "SecurityISIN",
                ],
            }

            for key, tags in field_mappings.items():
                for tag in tags:
                    match = soup.find(re.compile(f"^{tag}$", re.I))
                    if match and match.text.strip():
                        metadata[key] = match.text.strip()
                        break

        except Exception as e:
            print(f"[XBRLParser] Error parsing XML: {e}")

        return metadata
