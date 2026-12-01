"""
Web Scrapers and Data Ingestion for IPOs (BSE, NSE, NASDAQ) and Market News.
Includes live web scrapers, public API connectors, and robust fallback data feeds.
"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from analytics.models import IPORecord
from core.logger import log_info, log_warning
from core.cache import cache

CURATED_INDIAN_IPOS: List[Dict[str, Any]] = [
    {
        "company_name": "NTPC Green Energy Ltd",
        "symbol": "NTPCGREEN",
        "market": "NSE / BSE",
        "status": "RECENTLY_LISTED",
        "open_date": "2024-11-19",
        "close_date": "2024-11-22",
        "listing_date": "2024-11-27",
        "price_band": "₹102 - ₹108",
        "issue_size": "₹10,000 Cr",
        "gmp_premium_pct": 3.2,
        "listing_gain_pct": 3.5,
        "current_price": 111.8,
        "overall_sentiment": "BULLISH",
    },
    {
        "company_name": "Swiggy Ltd",
        "symbol": "SWIGGY",
        "market": "NSE / BSE",
        "status": "RECENTLY_LISTED",
        "open_date": "2024-11-06",
        "close_date": "2024-11-08",
        "listing_date": "2024-11-13",
        "price_band": "₹371 - ₹390",
        "issue_size": "₹11,327 Cr",
        "gmp_premium_pct": 5.8,
        "listing_gain_pct": 7.6,
        "current_price": 415.5,
        "overall_sentiment": "BULLISH",
    },
    {
        "company_name": "Hyundai Motor India Ltd",
        "symbol": "HYUNDAI",
        "market": "NSE / BSE",
        "status": "RECENTLY_LISTED",
        "open_date": "2024-10-15",
        "close_date": "2024-10-17",
        "listing_date": "2024-10-22",
        "price_band": "₹1,865 - ₹1,960",
        "issue_size": "₹27,870 Cr",
        "gmp_premium_pct": -1.5,
        "listing_gain_pct": -1.3,
        "current_price": 1820.0,
        "overall_sentiment": "NEUTRAL",
    },
    {
        "company_name": "Enviro Infra Engineers Ltd",
        "symbol": "EIEL",
        "market": "NSE / BSE",
        "status": "ACTIVE",
        "open_date": "2024-11-22",
        "close_date": "2024-11-26",
        "listing_date": "2024-11-29",
        "price_band": "₹140 - ₹148",
        "issue_size": "₹650 Cr",
        "gmp_premium_pct": 38.5,
        "listing_gain_pct": None,
        "current_price": None,
        "overall_sentiment": "VERY BULLISH",
    },
    {
        "company_name": "Afcons Infrastructure Ltd",
        "symbol": "AFCONS",
        "market": "NSE / BSE",
        "status": "RECENTLY_LISTED",
        "open_date": "2024-10-25",
        "close_date": "2024-10-29",
        "listing_date": "2024-11-04",
        "price_band": "₹440 - ₹463",
        "issue_size": "₹5,430 Cr",
        "gmp_premium_pct": -3.0,
        "listing_gain_pct": -4.2,
        "current_price": 445.0,
        "overall_sentiment": "CAUTION",
    },
    {
        "company_name": "Suraksha Diagnostic Ltd",
        "symbol": "SURAKSHA",
        "market": "NSE / BSE",
        "status": "UPCOMING",
        "open_date": "2024-11-29",
        "close_date": "2024-12-03",
        "listing_date": "2024-12-06",
        "price_band": "₹420 - ₹441",
        "issue_size": "₹846 Cr",
        "gmp_premium_pct": 12.0,
        "listing_gain_pct": None,
        "current_price": None,
        "overall_sentiment": "BULLISH",
    },
    {
        "company_name": "Waaree Energies Ltd",
        "symbol": "WAAREEENER",
        "market": "NSE / BSE",
        "status": "RECENTLY_LISTED",
        "open_date": "2024-10-21",
        "close_date": "2024-10-23",
        "listing_date": "2024-10-28",
        "price_band": "₹1,427 - ₹1,503",
        "issue_size": "₹4,321 Cr",
        "gmp_premium_pct": 98.0,
        "listing_gain_pct": 69.5,
        "current_price": 2850.0,
        "overall_sentiment": "VERY BULLISH",
    }
]

CURATED_US_IPOS: List[Dict[str, Any]] = [
    {
        "company_name": "Lineage Inc",
        "symbol": "LINE",
        "market": "NASDAQ",
        "status": "RECENTLY_LISTED",
        "open_date": "2024-07-25",
        "close_date": "2024-07-25",
        "listing_date": "2024-07-26",
        "price_band": "$78.00",
        "issue_size": "$4.44 B",
        "gmp_premium_pct": 4.5,
        "listing_gain_pct": 3.8,
        "current_price": 82.5,
        "overall_sentiment": "BULLISH",
    },
    {
        "company_name": "Rubrik Inc",
        "symbol": "RBRK",
        "market": "NYSE",
        "status": "RECENTLY_LISTED",
        "open_date": "2024-04-24",
        "close_date": "2024-04-24",
        "listing_date": "2024-04-25",
        "price_band": "$32.00",
        "issue_size": "$752 M",
        "gmp_premium_pct": 18.0,
        "listing_gain_pct": 15.6,
        "current_price": 46.2,
        "overall_sentiment": "VERY BULLISH",
    },
    {
        "company_name": "Astera Labs Inc",
        "symbol": "ALAB",
        "market": "NASDAQ",
        "status": "RECENTLY_LISTED",
        "open_date": "2024-03-19",
        "close_date": "2024-03-19",
        "listing_date": "2024-03-20",
        "price_band": "$36.00",
        "issue_size": "$713 M",
        "gmp_premium_pct": 65.0,
        "listing_gain_pct": 72.0,
        "current_price": 94.0,
        "overall_sentiment": "VERY BULLISH",
    },
    {
        "company_name": "Reddit Inc",
        "symbol": "RDDT",
        "market": "NYSE",
        "status": "RECENTLY_LISTED",
        "open_date": "2024-03-20",
        "close_date": "2024-03-20",
        "listing_date": "2024-03-21",
        "price_band": "$34.00",
        "issue_size": "$748 M",
        "gmp_premium_pct": 45.0,
        "listing_gain_pct": 48.0,
        "current_price": 138.0,
        "overall_sentiment": "VERY BULLISH",
    },
    {
        "company_name": "ServiceTitan Inc",
        "symbol": "TTAN",
        "market": "NASDAQ",
        "status": "UPCOMING",
        "open_date": "2024-12-05",
        "close_date": "2024-12-11",
        "listing_date": "2024-12-12",
        "price_band": "$52.00 - $57.00",
        "issue_size": "$600 M",
        "gmp_premium_pct": 14.5,
        "listing_gain_pct": None,
        "current_price": None,
        "overall_sentiment": "BULLISH",
    }
]

_BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/html, */*",
}


def _clean_ws(value: str) -> str:
    return " ".join((value or "").split())


def _norm_company_key(name: str) -> str:
    cleaned = _clean_ws(name).lower()
    for suffix in (" limited", " ltd.", " ltd", " (india)", " india"):
        cleaned = cleaned.replace(suffix, "")
    return "".join(ch for ch in cleaned if ch.isalnum())[:16]


def _parse_zerodha_dates(raw_date_col: str, fallback_listing: str) -> tuple[str, str]:
    """Extracts (open_date, close_date) from Zerodha IPO date column."""
    parts = [p.strip() for p in (raw_date_col or "").split("|") if p.strip()]
    display = parts[1] if len(parts) > 1 else (parts[0] if parts else fallback_listing or "TBD")
    display = _clean_ws(display)
    if "–" in display:
        open_part, close_part = [x.strip() for x in display.split("–", 1)]
        return open_part, close_part
    if "-" in display and "to be" not in display.lower():
        open_part, close_part = [x.strip() for x in display.split("-", 1)]
        return open_part, close_part
    return display or "TBD", ""


def _fetch_nse_ipo_lookup() -> Dict[str, Dict[str, Any]]:
    """Fetches NSE India active & upcoming IPO JSON keyed by uppercase symbol."""
    lookup: Dict[str, Dict[str, Any]] = {}
    urls = [
        ("ACTIVE", "https://www.nseindia.com/api/ipo-current-issue"),
        ("UPCOMING", "https://www.nseindia.com/api/all-upcoming-issues?category=ipo"),
    ]
    for status, url in urls:
        try:
            resp = requests.get(url, headers=_BROWSER_HEADERS, timeout=6)
            if resp.status_code != 200:
                continue
            payload = resp.json()
            if not isinstance(payload, list):
                continue
            for item in payload:
                sym = (item.get("symbol") or "").strip().upper()
                if sym:
                    item["_derived_status"] = status
                    lookup[sym] = item
        except Exception:
            continue
    return lookup


def _format_nse_issue_size(raw_shares: Any) -> str:
    try:
        shares = float(str(raw_shares).replace(",", "").strip())
        if shares >= 10_000_000:
            return f"{shares / 10_000_000:.2f} Cr Sh"
        if shares >= 100_000:
            return f"{shares / 100_000:.2f} L Sh"
        if shares > 0:
            return f"{int(shares):,} Sh"
    except Exception:
        pass
    return "Mainboard / SME"


def fetch_live_indian_ipos() -> List[IPORecord]:
    """
    Fetches live Indian IPOs directly from Zerodha's public IPO calendar
    (matching Zerodha Kite Bids) and enriches active/upcoming entries with NSE API data.
    """
    cache_key = "ipo_live_india_v2"
    cached = cache.get(cache_key)
    if cached:
        return [IPORecord(**item) for item in cached]

    nse_lookup = _fetch_nse_ipo_lookup()
    records: List[IPORecord] = []
    seen_symbols = set()
    seen_names = set()

    try:
        resp = requests.get("https://zerodha.com/ipo/", headers=_BROWSER_HEADERS, timeout=10)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            tables = soup.find_all("table")
            table_statuses = ["ACTIVE", "UPCOMING", "RECENTLY_LISTED"]
            table_limits = [20, 15, 10]

            for idx, table in enumerate(tables[:3]):
                status = table_statuses[idx]
                limit = table_limits[idx]
                rows = table.find_all("tr")[1 : limit + 1]
                for row in rows:
                    cols = [td.get_text(" | ", strip=True) for td in row.find_all("td")]
                    if len(cols) < 5:
                        continue

                    stock_parts = [_clean_ws(p) for p in cols[1].split("|") if _clean_ws(p)]
                    if not stock_parts:
                        continue
                    symbol = stock_parts[0].upper()
                    segment = stock_parts[1] if len(stock_parts) > 2 else "Equity"
                    company_name = stock_parts[-1] if len(stock_parts) >= 2 else symbol

                    listing_date = _clean_ws(cols[3])
                    open_date, close_date = _parse_zerodha_dates(cols[2], listing_date)
                    price_band = _clean_ws(cols[4])
                    if not price_band or price_band in ("–", "-"):
                        price_band = "TBD"

                    # Enrich with NSE live metadata if matched
                    nse_match = nse_lookup.get(symbol) or nse_lookup.get(symbol.replace("RUB", ""))
                    issue_size = f"NSE / BSE ({segment})"
                    sentiment = "BULLISH" if status == "ACTIVE" else ("NEUTRAL" if status == "UPCOMING" else "BULLISH")

                    if nse_match:
                        if nse_match.get("issueStartDate"):
                            open_date = nse_match["issueStartDate"]
                        if nse_match.get("issueEndDate"):
                            close_date = nse_match["issueEndDate"]
                        if nse_match.get("issueSize"):
                            issue_size = _format_nse_issue_size(nse_match["issueSize"])
                        no_of_time = nse_match.get("noOfTime")
                        try:
                            sub_x = float(no_of_time)
                            if sub_x >= 3.0:
                                sentiment = f"VERY BULLISH ({sub_x:.2f}x Sub)"
                            elif sub_x >= 1.0:
                                sentiment = f"BULLISH ({sub_x:.2f}x Sub)"
                        except Exception:
                            pass

                    if symbol in seen_symbols:
                        continue
                    seen_symbols.add(symbol)
                    seen_names.add(_norm_company_key(company_name))

                    records.append(IPORecord(
                        company_name=company_name,
                        symbol=symbol,
                        market=f"NSE / BSE ({segment})" if segment in ("SME", "Mainboard") else "NSE / BSE",
                        status=status,
                        open_date=open_date,
                        close_date=close_date,
                        listing_date=None if listing_date in ("–", "-", "") else listing_date,
                        price_band=price_band,
                        issue_size=issue_size,
                        gmp_premium_pct=None,
                        listing_gain_pct=None,
                        current_price=None,
                        overall_sentiment=sentiment,
                    ))
    except Exception as e:
        log_warning(f"Live Zerodha/NSE IPO fetch error ({e}), checking fallback.")

    # Add any NSE active/upcoming issues not already listed on Zerodha
    for sym, item in nse_lookup.items():
        cname = item.get("companyName") or sym
        if sym in seen_symbols or _norm_company_key(cname) in seen_names:
            continue
        seen_symbols.add(sym)
        seen_names.add(_norm_company_key(cname))
        records.append(IPORecord(
            company_name=item.get("companyName") or sym,
            symbol=sym,
            market=f"NSE ({item.get('segment') or item.get('series') or 'IPO'})",
            status=item.get("_derived_status", "ACTIVE"),
            open_date=item.get("issueStartDate") or "TBD",
            close_date=item.get("issueEndDate") or "",
            listing_date=None,
            price_band=(item.get("issuePrice") or "TBD").replace("Rs.", "₹"),
            issue_size=_format_nse_issue_size(item.get("issueSize")),
            gmp_premium_pct=None,
            listing_gain_pct=None,
            current_price=None,
            overall_sentiment="BULLISH",
        ))

    if not records:
        records = [IPORecord(**item) for item in CURATED_INDIAN_IPOS]

    cache.set(cache_key, [r.to_dict() for r in records], ttl=900)  # 15 min TTL
    return records


# Backwards-compatible alias
fetch_live_chittorgarh_ipos = fetch_live_indian_ipos


def fetch_us_ipos() -> List[IPORecord]:
    """
    Fetches live US IPO calendar from NASDAQ's official public calendar API.
    Falls back to curated US IPOs only if NASDAQ API is unavailable.
    """
    cache_key = "ipo_live_us_v2"
    cached = cache.get(cache_key)
    if cached:
        return [IPORecord(**item) for item in cached]

    records: List[IPORecord] = []
    try:
        resp = requests.get("https://api.nasdaq.com/api/ipo/calendar", headers=_BROWSER_HEADERS, timeout=10)
        if resp.status_code == 200:
            data = (resp.json() or {}).get("data") or {}

            upcoming_rows = (data.get("upcoming") or {}).get("upcomingTable", {}).get("rows") or (data.get("upcoming") or {}).get("rows") or []
            for row in upcoming_rows[:8]:
                sym = (row.get("proposedTickerSymbol") or "TBD").strip()
                price = row.get("proposedSharePrice") or "TBD"
                if price != "TBD" and not str(price).startswith("$"):
                    price = f"${price}"
                records.append(IPORecord(
                    company_name=row.get("companyName") or sym,
                    symbol=sym,
                    market=row.get("proposedExchange") or "NASDAQ",
                    status="UPCOMING",
                    open_date=row.get("expectedPriceDate") or "TBD",
                    close_date="",
                    listing_date=row.get("expectedPriceDate"),
                    price_band=price,
                    issue_size=row.get("dollarValueOfSharesOffered") or "TBD",
                    gmp_premium_pct=None,
                    listing_gain_pct=None,
                    current_price=None,
                    overall_sentiment="BULLISH",
                ))

            priced_rows = (data.get("priced") or {}).get("rows") or []
            for row in priced_rows[:6]:
                sym = (row.get("proposedTickerSymbol") or "TBD").strip()
                price = row.get("proposedSharePrice") or "TBD"
                if price != "TBD" and not str(price).startswith("$"):
                    price = f"${price}"
                records.append(IPORecord(
                    company_name=row.get("companyName") or sym,
                    symbol=sym,
                    market=row.get("proposedExchange") or "NASDAQ",
                    status="RECENTLY_LISTED",
                    open_date=row.get("pricedDate") or "TBD",
                    close_date="",
                    listing_date=row.get("pricedDate"),
                    price_band=price,
                    issue_size=row.get("dollarValueOfSharesOffered") or "TBD",
                    gmp_premium_pct=None,
                    listing_gain_pct=None,
                    current_price=None,
                    overall_sentiment="BULLISH",
                ))

            filed_rows = (data.get("filed") or {}).get("rows") or []
            for row in filed_rows[:4]:
                sym = (row.get("proposedTickerSymbol") or "FILED").strip()
                records.append(IPORecord(
                    company_name=row.get("companyName") or sym,
                    symbol=sym,
                    market="NASDAQ / US",
                    status="UPCOMING",
                    open_date=f"Filed {row.get('filedDate') or 'Recent'}",
                    close_date="",
                    listing_date=None,
                    price_band="TBD",
                    issue_size=row.get("dollarValueOfSharesOffered") or "TBD",
                    gmp_premium_pct=None,
                    listing_gain_pct=None,
                    current_price=None,
                    overall_sentiment="NEUTRAL",
                ))
    except Exception as e:
        log_warning(f"Live NASDAQ IPO fetch error ({e}), checking fallback.")

    if not records:
        records = [IPORecord(**item) for item in CURATED_US_IPOS]

    cache.set(cache_key, [r.to_dict() for r in records], ttl=900)
    return records
