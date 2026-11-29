"""
Data Models for Stock Analysis, Technicals, Fundamentals, Scores, and IPOs.
Enhanced with Supertrend, 2x ATR Trade Plan, Beneish M-Score, Sloan Ratio, and Magic Formula.
"""
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any

@dataclass
class TechnicalMetrics:
    current_price: float
    currency: str
    change_pct: float
    sma_20: float
    sma_50: float
    sma_150: float
    sma_200: float
    ema_50: float
    ema_200: float
    rsi_14: float
    macd_line: float
    macd_signal: float
    macd_hist: float
    bb_upper: float
    bb_middle: float
    bb_lower: float
    bb_pct_b: float
    volume: int
    avg_volume_20: int
    rvol: float                     # Relative volume
    high_52w: float
    low_52w: float
    dist_52w_high_pct: float
    dist_52w_low_pct: float
    minervini_stage_2: bool
    vcp_setup: bool                 # Volatility Contraction Pattern
    volume_dryup: bool
    rs_rating: int                  # Relative Strength (0-99)
    supertrend_val: float           # Supertrend indicator line price
    supertrend_direction: str       # "BULLISH" or "BEARISH"
    atr_14: float                   # 14-period Average True Range
    suggested_stop_loss: float      # 2x ATR Volatility Stop Loss
    suggested_target_1: float       # 1:2 Risk/Reward Target
    suggested_target_2: float       # 1:3 Risk/Reward Target
    golden_cross: bool
    rsi_signal: str
    macd_signal_label: str
    trend_verdict: str

@dataclass
class FundamentalMetrics:
    market_cap: float
    pe_ratio: Optional[float]
    forward_pe: Optional[float]
    peg_ratio: Optional[float]
    pb_ratio: Optional[float]
    ev_to_ebitda: Optional[float]
    fcf_yield_pct: Optional[float]
    eps_ttm: Optional[float]
    book_value: Optional[float]
    dividend_yield_pct: Optional[float]
    roe_pct: Optional[float]
    roce_pct: Optional[float]
    debt_to_equity: Optional[float]
    current_ratio: Optional[float]
    quick_ratio: Optional[float]
    free_cash_flow: Optional[float]
    revenue_growth_yoy_pct: Optional[float]
    profit_margin_pct: Optional[float]
    institutional_holding_pct: Optional[float]
    promoter_pledged_pct: Optional[float]
    piotroski_f_score: int          # 0 to 9 score
    can_slim_score: int             # 0 to 7 score (William O'Neil)
    trending_value_score: int       # 0 to 100 score (O'Shaughnessy)
    magic_formula_score: int        # 0 to 100 score (Joel Greenblatt)
    sloan_ratio_pct: Optional[float]# Sloan Accrual Ratio % (<0 = Cash rich, >10% = Accrual risk)
    accrual_anomaly_risk: bool      # True if earnings heavily driven by non-cash accruals
    beneish_m_score: Optional[float]# Beneish M-Score (< -1.78 = Clean, > -1.78 = Manipulation Risk)
    earnings_manipulation_risk: bool
    graham_number: Optional[float]
    graham_discount_pct: Optional[float]
    altman_z_zone: str              # "SAFE", "GREY", "DISTRESS"

@dataclass
class ScoreBreakdown:
    technical_score: float          # Max 35
    fundamental_score: float        # Max 35
    valuation_score: float          # Max 20
    momentum_score: float           # Max 10
    total_score: float              # 0 to 100
    verdict: str                    # "STRONG BUY", "BUY", "HOLD", "WEAK", "AVOID"
    badge: str
    strategies_matched: List[str]
    trade_plan: Dict[str, Any]      # Entry, Stop Loss, Target 1, Target 2, Risk/Reward
    reasons_bullish: List[str]
    reasons_bearish: List[str]

@dataclass
class StockReport:
    ticker: str
    name: str
    market: str
    sector: str
    industry: str
    technicals: TechnicalMetrics
    fundamentals: FundamentalMetrics
    score: ScoreBreakdown

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StockReport":
        technicals = TechnicalMetrics(**data["technicals"])
        fundamentals = FundamentalMetrics(**data["fundamentals"])
        score = ScoreBreakdown(**data["score"])
        return cls(
            ticker=data["ticker"],
            name=data["name"],
            market=data["market"],
            sector=data["sector"],
            industry=data["industry"],
            technicals=technicals,
            fundamentals=fundamentals,
            score=score
        )

@dataclass
class IPORecord:
    company_name: str
    symbol: str
    market: str
    status: str
    open_date: str
    close_date: str
    listing_date: Optional[str]
    price_band: str
    issue_size: str
    gmp_premium_pct: Optional[float]
    listing_gain_pct: Optional[float]
    current_price: Optional[float]
    overall_sentiment: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
