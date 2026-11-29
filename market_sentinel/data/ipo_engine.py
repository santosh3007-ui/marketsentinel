"""
IPO Intelligence Engine
Combines upcoming, active, and recently listed IPOs for BSE, NSE, and NASDAQ.
"""
from typing import List, Optional
from analytics.models import IPORecord
from data.scrapers import fetch_live_chittorgarh_ipos, fetch_us_ipos

class IPOEngine:
    def get_all_ipos(self, market: str = "all", status: str = "all") -> List[IPORecord]:
        """
        Retrieves IPOs filtered by market ('india', 'us', 'all') and status.
        """
        records: List[IPORecord] = []

        if market in ["india", "nse", "bse", "all"]:
            records.extend(fetch_live_chittorgarh_ipos())

        if market in ["us", "nasdaq", "nyse", "all"]:
            records.extend(fetch_us_ipos())

        if status != "all":
            records = [r for r in records if r.status.upper() == status.upper()]

        return records

    def get_upcoming_ipos(self, market: str = "all") -> List[IPORecord]:
        return self.get_all_ipos(market=market, status="UPCOMING")

    def get_active_ipos(self, market: str = "all") -> List[IPORecord]:
        return self.get_all_ipos(market=market, status="ACTIVE")

    def get_recently_listed_ipos(self, market: str = "all") -> List[IPORecord]:
        return self.get_all_ipos(market=market, status="RECENTLY_LISTED")

ipo_engine = IPOEngine()
