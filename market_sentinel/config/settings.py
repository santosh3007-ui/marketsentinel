"""
MarketSentinel Configuration Settings
Global parameters, scoring weights, technical and fundamental indicators thresholds.
"""
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, Any

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data_storage"
DATA_DIR.mkdir(exist_ok=True)
CACHE_DB_PATH = DATA_DIR / "cache.sqlite"
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(exist_ok=True)

# Cache TTL (in seconds) - 1 hour default to prevent rate limits
CACHE_TTL_SECONDS = 3600

# Quantitative Weights (Sum to 100)
SCORING_WEIGHTS = {
    "technicals": 35,     # Minervini Stage 2, RSI, MACD, Moving Averages, RVOL
    "fundamentals": 35,   # Piotroski F-score, ROE/ROCE, Debt/Equity, FCF
    "valuation": 20,      # Graham Number, P/E vs Growth, PEG, P/B
    "momentum": 10,       # 1M/3M/6M Relative Strength & Price Performance
}

# Technical Indicator Parameters
TECHNICAL_PARAMS = {
    "rsi_period": 14,
    "rsi_oversold": 30,
    "rsi_overbought": 70,
    "rsi_bullish_min": 45,
    "rsi_bullish_max": 68,
    "macd_fast": 12,
    "macd_slow": 26,
    "macd_signal": 9,
    "bb_period": 20,
    "bb_std": 2.0,
    "sma_short": 20,
    "sma_medium": 50,
    "sma_trend": 150,
    "sma_long": 200,
    "rvol_breakout_mult": 1.4, # 1.4x 20-day average volume
}

# Fundamental & Valuation Parameters
FUNDAMENTAL_PARAMS = {
    "min_piotroski_pass": 6,
    "high_piotroski": 8,
    "low_piotroski": 3,
    "peg_undervalued": 1.0,
    "peg_overvalued": 2.0,
    "target_debt_to_equity": 0.5,
    "max_debt_to_equity": 1.5,
    "min_roe": 14.0,       # 14%
    "min_roce": 15.0,      # 15%
    "altman_safe": 2.99,
    "altman_distress": 1.81,
}

# Verdict Categories
VERDICTS = {
    "STRONG_BUY": {"min": 78, "label": "STRONG BUY", "color": "green", "badge": "🟢 STRONG BUY"},
    "BUY": {"min": 64, "label": "BUY / ACCUMULATE", "color": "cyan", "badge": "🔵 BUY"},
    "NEUTRAL": {"min": 45, "label": "NEUTRAL / HOLD", "color": "yellow", "badge": "🟡 HOLD"},
    "WEAK": {"min": 30, "label": "WEAK / CAUTION", "color": "magenta", "badge": "🟠 WEAK"},
    "AVOID": {"min": 0, "label": "AVOID / SELL", "color": "red", "badge": "🔴 AVOID"},
}
