"""
Data Provider for Market Quotes and Fundamentals.
Supports BSE (.BO), NSE (.NS), NASDAQ, NYSE, and S&P 500 stocks.
"""
import yfinance as yf
import pandas as pd
import numpy as np
from typing import Optional, Dict, Any, Tuple
from core.cache import cache
from core.logger import log_info, log_warning, log_error
from analytics.technicals import analyze_technicals
from analytics.fundamentals import analyze_fundamentals
from analytics.scoring import compute_quantitative_score
from analytics.models import StockReport

class MarketDataProvider:
    def __init__(self, cache_enabled: bool = True):
        self.cache_enabled = cache_enabled

    def get_market_currency(self, ticker: str) -> str:
        if ticker.endswith(".NS") or ticker.endswith(".BO"):
            return "₹"
        return "$"

    def get_market_name(self, ticker: str) -> str:
        if ticker.endswith(".NS"):
            return "NSE"
        elif ticker.endswith(".BO"):
            return "BSE"
        else:
            return "NASDAQ / US"

    def fetch_stock_data(self, ticker: str) -> Optional[StockReport]:
        """
        Fetches historical price data and fundamental data for a given ticker,
        evaluates quantitative formulas, and returns a StockReport.
        """
        cache_key = f"stock_report_{ticker}"
        if self.cache_enabled:
            cached = cache.get(cache_key)
            if cached:
                try:
                    return StockReport.from_dict(cached)
                except Exception:
                    pass

        try:
            yt = yf.Ticker(ticker)
            # Fetch 1 year of daily data for 200 SMA & Minervini stage 2 template
            hist = yt.history(period="1y", interval="1d")
            # Some BSE (.BO) tickers return sparse 1y history on Yahoo Finance; supplement from dual-listed .NS if needed
            if (hist.empty or len(hist) < 30) and ticker.endswith(".BO"):
                ns_hist = yf.Ticker(ticker[:-3] + ".NS").history(period="1y", interval="1d")
                if not ns_hist.empty and len(ns_hist) >= 30:
                    if not hist.empty:
                        # Preserve latest BSE close on top of NSE 1y technical history
                        latest_bo_close = float(hist["Close"].iloc[-1])
                        ns_hist.iloc[-1, ns_hist.columns.get_loc("Close")] = latest_bo_close
                    hist = ns_hist
            if hist.empty or len(hist) < 30:
                log_warning(f"Insufficient historical price data for {ticker}")
                return None

            info = {}
            try:
                info = yt.info or {}
            except Exception as e:
                log_warning(f"Could not fetch full info for {ticker}: {e}")

            currency = self.get_market_currency(ticker)
            market = self.get_market_name(ticker)

            # Analyze technicals
            technicals = analyze_technicals(hist, currency=currency)
            if not technicals:
                return None

            # Analyze fundamentals with CAN SLIM and VCP parameters
            above_200 = technicals.current_price > technicals.sma_200
            fundamentals = analyze_fundamentals(
                info,
                technicals.current_price,
                dist_52w_high_pct=technicals.dist_52w_high_pct,
                rvol=technicals.rvol,
                rs_rating=technicals.rs_rating,
                above_200_sma=above_200
            )

            # Compute composite quantitative score
            score = compute_quantitative_score(technicals, fundamentals)

            name = info.get("shortName") or info.get("longName") or ticker
            sector = info.get("sector") or "Diversified"
            industry = info.get("industry") or "General"

            report = StockReport(
                ticker=ticker,
                name=name,
                market=market,
                sector=sector,
                industry=industry,
                technicals=technicals,
                fundamentals=fundamentals,
                score=score
            )

            if self.cache_enabled:
                cache.set(cache_key, report.to_dict(), ttl=300) # 5 min live cache

            return report

        except Exception as e:
            log_error(f"Failed to analyze {ticker}: {e}")
            return None

data_provider = MarketDataProvider()
