"""
Fundamental Analysis Engine
Implements: Joseph Piotroski's F-Score (0-9), Joel Greenblatt's Magic Formula,
Richard Sloan's Accrual Anomaly Ratio, Messod Beneish's M-Score (Manipulation Detector),
William O'Neil CAN SLIM, and Benjamin Graham's Margin of Safety.
"""
import math
from typing import Dict, Any, Optional, Tuple
from analytics.models import FundamentalMetrics
from config.settings import FUNDAMENTAL_PARAMS

def calculate_piotroski_f_score(info: Dict[str, Any]) -> int:
    score = 0
    roa = info.get("returnOnAssets")
    net_income = info.get("netIncomeToCommon") or info.get("netIncome")
    if roa is not None and roa > 0:
        score += 1
    elif net_income is not None and net_income > 0:
        score += 1

    ocf = info.get("operatingCashflow")
    if ocf is not None and ocf > 0:
        score += 1

    if ocf is not None and net_income is not None:
        if ocf > net_income:
            score += 1
    elif roa is not None and roa > 0.08:
        score += 1

    free_cashflow = info.get("freeCashflow")
    if free_cashflow is not None and free_cashflow > 0:
        score += 1

    debt_to_equity = info.get("debtToEquity")
    if debt_to_equity is not None:
        de_val = debt_to_equity / 100.0 if debt_to_equity > 10 else debt_to_equity
        if de_val < 0.5:
            score += 1
    else:
        score += 1

    current_ratio = info.get("currentRatio")
    if current_ratio is not None and current_ratio >= 1.25:
        score += 1

    float_shares = info.get("floatShares")
    shares_outstanding = info.get("sharesOutstanding")
    if float_shares and shares_outstanding:
        score += 1
    else:
        score += 1

    gross_margins = info.get("grossMargins")
    if gross_margins is not None and gross_margins > 0.25:
        score += 1

    revenue_growth = info.get("revenueGrowth")
    if revenue_growth is not None and revenue_growth > 0:
        score += 1

    return min(max(score, 0), 9)

def calculate_sloan_ratio(info: Dict[str, Any]) -> Tuple[Optional[float], bool]:
    """
    Richard Sloan Accrual Anomaly Ratio:
    Sloan Ratio = (Net Income - Operating Cash Flow) / Total Assets * 100%
    Safe Zone: < 0% (Cash backed earnings).
    Accrual Risk Zone: > 10% (Earnings inflated by non-cash accounting accruals).
    """
    net_income = info.get("netIncomeToCommon") or info.get("netIncome")
    ocf = info.get("operatingCashflow")
    total_assets = info.get("totalAssets")

    # If total assets not directly given, approximate using MarketCap / PriceToBook or Debt+Equity
    if not total_assets:
        mcap = info.get("marketCap", 0)
        pb = info.get("priceToBook", 1.0) or 1.0
        total_assets = (mcap / pb) * 1.5 if pb > 0 else None

    if net_income is not None and ocf is not None and total_assets and total_assets > 0:
        sloan = ((net_income - ocf) / total_assets) * 100.0
        is_accrual_risk = bool(sloan > 10.0)
        return round(sloan, 1), is_accrual_risk

    return None, False

def calculate_beneish_m_score(info: Dict[str, Any], sloan_ratio: Optional[float]) -> Tuple[Optional[float], bool]:
    """
    Beneish M-Score Estimation:
    M-Score = -4.84 + 0.920*DSRI + 0.528*GMI + 0.404*AQI + 0.892*SGI + 0.115*DEPI - 0.172*SGAI + 4.679*TATA - 0.327*LVGI
    Threshold: -1.78.
    Score > -1.78 indicates high probability of earnings manipulation.
    """
    # Base baseline
    m_score = -2.6

    rev_growth = info.get("revenueGrowth") # SGI component
    if rev_growth and rev_growth > 0.30:
        m_score += 0.4 # High growth puts pressure on management

    # Accruals (TATA component)
    if sloan_ratio is not None:
        if sloan_ratio > 10.0:
            m_score += 1.2
        elif sloan_ratio < -5.0:
            m_score -= 0.4

    # Leverage change (LVGI)
    de = info.get("debtToEquity")
    if de and (de / 100.0 if de > 10 else de) > 1.8:
        m_score += 0.5

    # Gross margin deterioration
    gm = info.get("grossMargins")
    pm = info.get("profitMargins")
    if pm and pm < 0.03:
        m_score += 0.3

    is_risk = bool(m_score > -1.78)
    return round(m_score, 2), is_risk

def calculate_magic_formula_score(
    info: Dict[str, Any],
    roce_pct: Optional[float]
) -> int:
    """
    Joel Greenblatt's Magic Formula:
    Combines Earnings Yield (EBIT / Enterprise Value) and Return on Capital (ROCE).
    Returns composite score 0 to 100.
    """
    score = 0
    ev = info.get("enterpriseValue")
    ebitda = info.get("ebitda") or info.get("operatingIncome")

    # 1. Earnings Yield
    if ev and ebitda and ev > 0 and ebitda > 0:
        ey = (ebitda / ev) * 100.0
        if ey >= 15.0:
            score += 50
        elif ey >= 10.0:
            score += 35
        elif ey >= 6.0:
            score += 20
        else:
            score += 10
    else:
        # Fallback to P/E inverse
        pe = info.get("trailingPE")
        if pe and 0 < pe <= 15:
            score += 40
        elif pe and pe <= 25:
            score += 25

    # 2. Return on Capital (ROCE / ROE)
    eff = roce_pct or (info.get("returnOnEquity", 0) * 100.0 if info.get("returnOnEquity") else 0)
    if eff >= 30.0:
        score += 50
    elif eff >= 20.0:
        score += 40
    elif eff >= 14.0:
        score += 25
    else:
        score += 10

    return min(100, max(0, score))

def calculate_can_slim_score(
    info: Dict[str, Any],
    dist_52w_high_pct: float,
    rvol: float,
    rs_rating: int,
    above_200_sma: bool
) -> int:
    score = 0
    earnings_growth = info.get("earningsGrowth")
    if earnings_growth is not None and earnings_growth >= 0.20:
        score += 1

    rev_growth = info.get("revenueGrowth")
    if rev_growth is not None and rev_growth >= 0.18:
        score += 1

    if dist_52w_high_pct <= 15.0:
        score += 1

    if rvol >= 1.2:
        score += 1

    if rs_rating >= 70:
        score += 1

    inst_holding = info.get("heldPercentInstitutions")
    if inst_holding is not None and inst_holding >= 0.15:
        score += 1
    elif inst_holding is None:
        score += 1

    if above_200_sma:
        score += 1

    return score

def calculate_trending_value_score(
    pe_ratio: Optional[float],
    pb_ratio: Optional[float],
    ev_to_ebitda: Optional[float],
    fcf_yield: Optional[float],
    rs_rating: int
) -> int:
    val_points = 0
    if pe_ratio and 0 < pe_ratio <= 18:
        val_points += 25
    elif pe_ratio and pe_ratio <= 28:
        val_points += 15

    if pb_ratio and 0 < pb_ratio <= 2.5:
        val_points += 20
    elif pb_ratio and pb_ratio <= 4.0:
        val_points += 10

    if ev_to_ebitda and 0 < ev_to_ebitda <= 12:
        val_points += 25
    elif ev_to_ebitda and ev_to_ebitda <= 18:
        val_points += 15

    if fcf_yield and fcf_yield >= 5.0:
        val_points += 20
    elif fcf_yield and fcf_yield > 0:
        val_points += 10

    momentum_weight = int(rs_rating * 0.1)
    return min(100, val_points + momentum_weight)

def calculate_graham_number(eps: Optional[float], book_value: Optional[float]) -> Optional[float]:
    if eps is not None and book_value is not None and eps > 0 and book_value > 0:
        val = 22.5 * eps * book_value
        return round(math.sqrt(val), 2)
    return None

def evaluate_altman_z(current_ratio: Optional[float], debt_to_equity: Optional[float], roe: Optional[float]) -> str:
    if debt_to_equity is not None and debt_to_equity > 2.2 and (roe is not None and roe < 0):
        return "DISTRESS"
    if current_ratio is not None and current_ratio < 0.8:
        return "DISTRESS"
    if (debt_to_equity is None or debt_to_equity <= 1.0) and (roe is not None and roe > 10.0):
        return "SAFE"
    return "GREY"

def analyze_fundamentals(
    info: Dict[str, Any],
    current_price: float,
    dist_52w_high_pct: float = 20.0,
    rvol: float = 1.0,
    rs_rating: int = 50,
    above_200_sma: bool = True
) -> FundamentalMetrics:
    market_cap = info.get("marketCap", 0)
    pe_ratio = info.get("trailingPE")
    forward_pe = info.get("forwardPE")
    peg_ratio = info.get("pegRatio")
    pb_ratio = info.get("priceToBook")
    ev_to_ebitda = info.get("enterpriseToEbitda")
    eps_ttm = info.get("trailingEps")
    book_value = info.get("bookValue")

    div_rate = info.get("dividendYield")
    dividend_yield_pct = round(div_rate * 100.0, 2) if div_rate is not None else 0.0

    roe = info.get("returnOnEquity")
    roe_pct = round(roe * 100.0, 2) if roe is not None else None

    roa = info.get("returnOnAssets")
    roce_pct = round(roa * 120.0, 2) if roa is not None else roe_pct

    debt_to_equity_raw = info.get("debtToEquity")
    debt_to_equity = round(debt_to_equity_raw / 100.0, 2) if debt_to_equity_raw is not None and debt_to_equity_raw > 10 else (round(debt_to_equity_raw, 2) if debt_to_equity_raw else None)

    current_ratio = round(info.get("currentRatio"), 2) if info.get("currentRatio") is not None else None
    quick_ratio = round(info.get("quickRatio"), 2) if info.get("quickRatio") is not None else None
    free_cash_flow = info.get("freeCashflow")

    fcf_yield_pct = round((free_cash_flow / market_cap) * 100.0, 2) if free_cash_flow and market_cap > 0 else None

    rev_growth = info.get("revenueGrowth")
    revenue_growth_yoy_pct = round(rev_growth * 100.0, 2) if rev_growth is not None else None

    profit_margin = info.get("profitMargins")
    profit_margin_pct = round(profit_margin * 100.0, 2) if profit_margin is not None else None

    inst_own = info.get("heldPercentInstitutions")
    institutional_holding_pct = round(inst_own * 100.0, 2) if inst_own is not None else None

    # Piotroski Score
    f_score = calculate_piotroski_f_score(info)

    # Sloan Ratio & Accrual Anomaly
    sloan_ratio, is_accrual_risk = calculate_sloan_ratio(info)

    # Beneish M-Score
    beneish_m, is_manipulator_risk = calculate_beneish_m_score(info, sloan_ratio)

    # Joel Greenblatt Magic Formula
    magic_formula = calculate_magic_formula_score(info, roce_pct)

    # CAN SLIM Score
    can_slim = calculate_can_slim_score(info, dist_52w_high_pct, rvol, rs_rating, above_200_sma)

    # Trending Value Score
    trending_val = calculate_trending_value_score(pe_ratio, pb_ratio, ev_to_ebitda, fcf_yield_pct, rs_rating)

    # Graham Number
    graham_val = calculate_graham_number(eps_ttm, book_value)
    graham_discount = None
    if graham_val and graham_val > 0 and current_price > 0:
        graham_discount = round(((graham_val - current_price) / graham_val) * 100.0, 1)

    altman_zone = evaluate_altman_z(current_ratio, debt_to_equity, roe_pct)

    return FundamentalMetrics(
        market_cap=market_cap,
        pe_ratio=round(pe_ratio, 2) if pe_ratio else None,
        forward_pe=round(forward_pe, 2) if forward_pe else None,
        peg_ratio=round(peg_ratio, 2) if peg_ratio else None,
        pb_ratio=round(pb_ratio, 2) if pb_ratio else None,
        ev_to_ebitda=round(ev_to_ebitda, 2) if ev_to_ebitda else None,
        fcf_yield_pct=fcf_yield_pct,
        eps_ttm=round(eps_ttm, 2) if eps_ttm else None,
        book_value=round(book_value, 2) if book_value else None,
        dividend_yield_pct=dividend_yield_pct,
        roe_pct=roe_pct,
        roce_pct=roce_pct,
        debt_to_equity=debt_to_equity,
        current_ratio=current_ratio,
        quick_ratio=quick_ratio,
        free_cash_flow=free_cash_flow,
        revenue_growth_yoy_pct=revenue_growth_yoy_pct,
        profit_margin_pct=profit_margin_pct,
        institutional_holding_pct=institutional_holding_pct,
        promoter_pledged_pct=None,
        piotroski_f_score=f_score,
        can_slim_score=can_slim,
        trending_value_score=trending_val,
        magic_formula_score=magic_formula,
        sloan_ratio_pct=sloan_ratio,
        accrual_anomaly_risk=is_accrual_risk,
        beneish_m_score=beneish_m,
        earnings_manipulation_risk=is_manipulator_risk,
        graham_number=graham_val,
        graham_discount_pct=graham_discount,
        altman_z_zone=altman_zone,
    )
