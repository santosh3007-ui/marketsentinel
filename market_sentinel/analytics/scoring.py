"""
Quantitative Scoring Engine
Combines Technicals (Minervini Stage 2 & VCP, Supertrend), Fundamentals (Piotroski, CAN SLIM, Magic Formula),
Forensic Quality (Sloan Ratio, Beneish M-Score), Valuation, and Risk Management Trade Plan.
"""
from typing import Tuple, List, Dict, Any
from analytics.models import TechnicalMetrics, FundamentalMetrics, ScoreBreakdown
from config.settings import VERDICTS

def compute_quantitative_score(
    tech: TechnicalMetrics,
    fund: FundamentalMetrics
) -> ScoreBreakdown:
    bullish_reasons: List[str] = []
    bearish_reasons: List[str] = []
    strategies_matched: List[str] = []

    # 1. Technical Score (Max 35)
    tech_score = 0.0

    # Minervini Stage 2 & VCP
    if tech.minervini_stage_2:
        tech_score += 10.0
        bullish_reasons.append("Minervini Stage 2 Uptrend: Price > 50 > 150 > 200 SMA, uptrend confirmed")
        if tech.vcp_setup:
            tech_score += 3.0
            strategies_matched.append("MINERVINI_VCP")
            bullish_reasons.append("Minervini VCP Setup: Tight volatility contraction (5-day range < 50% of 20-day range)")
    elif tech.trend_verdict == "UPTREND":
        tech_score += 7.0
        bullish_reasons.append("Technical Uptrend: Trading above 50 and 200 SMA")
    elif tech.trend_verdict == "DOWNTREND":
        tech_score += 1.0
        bearish_reasons.append("Technical Downtrend: Trading below major moving averages")
    else:
        tech_score += 4.0

    # Supertrend Indicator
    if tech.supertrend_direction == "BULLISH":
        tech_score += 4.0
        strategies_matched.append("SUPERTREND_BULLISH")
        bullish_reasons.append(f"Supertrend 🟢 BULLISH (Support trailing stop at {tech.currency}{tech.supertrend_val})")
    else:
        bearish_reasons.append(f"Supertrend 🔴 BEARISH (Resistance ceiling at {tech.currency}{tech.supertrend_val})")

    # Moving Average Alignment / Golden Cross
    if tech.golden_cross:
        tech_score += 4.0
        bullish_reasons.append("Golden Cross active (50 EMA > 200 EMA)")
    else:
        bearish_reasons.append("Death Cross / Bearish MA regime (50 EMA < 200 EMA)")

    # Volume Dry-up before breakout
    if tech.volume_dryup and tech.dist_52w_high_pct <= 15.0:
        bullish_reasons.append("Volume Dry-Up (<0.6x avg vol): Institutional supply exhaustion near highs")

    # Relative Strength (RS Rating)
    if tech.rs_rating >= 80:
        tech_score += 4.0
        bullish_reasons.append(f"Elite Relative Strength (RS {tech.rs_rating}/99): Outperforming 80%+ of the market")
    elif tech.rs_rating >= 65:
        tech_score += 2.0

    # RSI (14)
    if 45.0 <= tech.rsi_14 <= 68.0:
        tech_score += 4.0
        bullish_reasons.append(f"Optimal Bullish RSI ({tech.rsi_14}): Healthy accumulation zone")
    elif tech.rsi_14 < 30.0:
        tech_score += 3.0
        bullish_reasons.append(f"Oversold RSI ({tech.rsi_14}): Mean-reversion rebound candidate")
    elif tech.rsi_14 > 72.0:
        tech_score += 1.0
        bearish_reasons.append(f"Overbought RSI ({tech.rsi_14}): Short-term pullback risk")
    else:
        tech_score += 2.0

    # MACD Signal
    if "BULLISH" in tech.macd_signal_label:
        tech_score += 3.0
        bullish_reasons.append(f"MACD Momentum: {tech.macd_signal_label}")
    elif "BEARISH" in tech.macd_signal_label:
        bearish_reasons.append(f"MACD Bearish Pressure: {tech.macd_signal_label}")
    else:
        tech_score += 1.5

    # Relative Volume (RVOL)
    if tech.rvol >= 1.4:
        tech_score += 3.0
        strategies_matched.append("VOLUME_BREAKOUT")
        bullish_reasons.append(f"Institutional Volume Surge: RVOL is {tech.rvol}x the 20-day average")

    tech_score = min(35.0, max(0.0, tech_score))

    # 2. Fundamental & Forensic Score (Max 35)
    fund_score = 0.0

    # CAN SLIM (0-7)
    if fund.can_slim_score >= 5:
        fund_score += 7.0
        strategies_matched.append("CAN_SLIM_GROWTH")
        bullish_reasons.append(f"William O'Neil CAN SLIM Match ({fund.can_slim_score}/7 criteria met)")
    elif fund.can_slim_score >= 3:
        fund_score += 4.0

    # Piotroski F-Score (0-9)
    if fund.piotroski_f_score >= 8:
        fund_score += 10.0
        bullish_reasons.append(f"Elite Piotroski F-Score ({fund.piotroski_f_score}/9): Pristine profitability")
    elif fund.piotroski_f_score >= 6:
        fund_score += 7.0
        bullish_reasons.append(f"Strong Piotroski F-Score ({fund.piotroski_f_score}/9): Financially sound")
    elif fund.piotroski_f_score <= 3:
        fund_score += 1.0
        bearish_reasons.append(f"Weak Piotroski F-Score ({fund.piotroski_f_score}/9): Potential value trap")
    else:
        fund_score += 4.0

    # Joel Greenblatt Magic Formula
    if fund.magic_formula_score >= 70:
        fund_score += 5.0
        strategies_matched.append("MAGIC_FORMULA")
        bullish_reasons.append(f"Greenblatt Magic Formula ({fund.magic_formula_score}/100): High Earnings Yield + High Return on Capital")

    # Forensic Accounting Audit (Sloan Ratio & Beneish M-Score)
    if not fund.accrual_anomaly_risk and not fund.earnings_manipulation_risk and fund.piotroski_f_score >= 6:
        strategies_matched.append("FORENSIC_CLEAN")
        fund_score += 4.0
        bullish_reasons.append("Forensic Audit Passed: Cash-backed earnings (Low Sloan Ratio & Clean Beneish M-Score)")
    else:
        if fund.accrual_anomaly_risk:
            fund_score -= 4.0
            bearish_reasons.append(f"Sloan Accrual Red Flag ({fund.sloan_ratio_pct}%): Net income heavily outpaces actual operating cash flows")
        if fund.earnings_manipulation_risk:
            fund_score -= 5.0
            bearish_reasons.append(f"Beneish M-Score Warning ({fund.beneish_m_score} > -1.78): Elevated risk of aggressive accounting or earnings manipulation")

    # Return on Equity (ROE) & ROCE
    if fund.roe_pct is not None:
        if fund.roe_pct >= 20.0:
            fund_score += 5.0
            bullish_reasons.append(f"Buffett-grade ROE: {fund.roe_pct}% return on equity")
        elif fund.roe_pct >= 14.0:
            fund_score += 3.0
        elif fund.roe_pct < 0:
            bearish_reasons.append(f"Negative Return on Equity: {fund.roe_pct}%")

    # Debt-to-Equity & Debt Free Filter
    if fund.debt_to_equity is not None:
        if fund.debt_to_equity < 0.15:
            fund_score += 4.0
            if fund.roce_pct and fund.roce_pct >= 15.0 and fund.piotroski_f_score >= 7:
                strategies_matched.append("DEBT_FREE_COMPOUNDER")
                bullish_reasons.append(f"Debt-Free Compounder: D/E {fund.debt_to_equity} with ROCE {fund.roce_pct}%")
        elif fund.debt_to_equity <= 0.6:
            fund_score += 2.0
        elif fund.debt_to_equity > 1.8:
            bearish_reasons.append(f"High Debt-to-Equity: {fund.debt_to_equity}")

    fund_score = min(35.0, max(0.0, fund_score))

    # 3. Valuation Score (Max 20)
    val_score = 0.0

    # Peter Lynch PEG Ratio
    if fund.peg_ratio is not None and fund.peg_ratio > 0:
        if fund.peg_ratio < 1.0:
            val_score += 9.0
            bullish_reasons.append(f"Lynch PEG Undervalued: PEG {fund.peg_ratio} < 1.0 indicates growth at a discount")
        elif fund.peg_ratio <= 1.6:
            val_score += 6.0
        elif fund.peg_ratio > 2.5:
            val_score += 1.0
            bearish_reasons.append(f"High PEG Ratio ({fund.peg_ratio}): Price reflects steep future expectations")
    else:
        val_score += 4.0

    # Trending Value Match
    if fund.trending_value_score >= 65 and tech.rs_rating >= 50:
        strategies_matched.append("TRENDING_VALUE")
        val_score += 4.0
        bullish_reasons.append(f"O'Shaughnessy Trending Value ({fund.trending_value_score}/100): Cheap value confirmed by momentum")

    # Graham Margin of Safety
    if fund.graham_discount_pct is not None:
        if fund.graham_discount_pct > 10.0:
            val_score += 5.0
            bullish_reasons.append(f"Graham Margin of Safety: Trading {fund.graham_discount_pct}% below Graham Number")
        elif fund.graham_discount_pct < -40.0:
            bearish_reasons.append(f"High Premium: Trading {-fund.graham_discount_pct}% above classic Graham fair value")
        else:
            val_score += 2.0

    # EV / EBITDA
    if fund.ev_to_ebitda and 0 < fund.ev_to_ebitda <= 14.0:
        val_score += 2.0

    val_score = min(20.0, max(0.0, val_score))

    # 4. Momentum Score (Max 10)
    mom_score = 0.0

    if tech.dist_52w_high_pct <= 10.0:
        mom_score += 5.0
        bullish_reasons.append(f"Market Leadership: Within {tech.dist_52w_high_pct}% of 52-week high")
    elif tech.dist_52w_high_pct <= 20.0:
        mom_score += 3.0
    elif tech.dist_52w_high_pct > 35.0:
        bearish_reasons.append(f"Lagging Price Action: {tech.dist_52w_high_pct}% off 52-week high")

    if tech.dist_52w_low_pct >= 30.0:
        mom_score += 3.0

    if tech.change_pct > 0:
        mom_score += 2.0

    mom_score = min(10.0, max(0.0, mom_score))

    if fund.roe_pct and fund.roe_pct >= 18.0 and fund.debt_to_equity and fund.debt_to_equity <= 0.5 and fund.piotroski_f_score >= 7:
        strategies_matched.append("BUFFETT_MOAT")

    if fund.altman_z_zone == "DISTRESS" or fund.piotroski_f_score <= 3:
        strategies_matched.append("HIGH_RISK_DISTRESS")
        bearish_reasons.append("Altman Z / Piotroski Distress Warning: Elevated bankruptcy or financial risk")

    # Total Score
    total_score = round(tech_score + fund_score + val_score + mom_score, 1)

    # Verdict
    if total_score >= VERDICTS["STRONG_BUY"]["min"]:
        verdict = VERDICTS["STRONG_BUY"]["label"]
        badge = VERDICTS["STRONG_BUY"]["badge"]
    elif total_score >= VERDICTS["BUY"]["min"]:
        verdict = VERDICTS["BUY"]["label"]
        badge = VERDICTS["BUY"]["badge"]
    elif total_score >= VERDICTS["NEUTRAL"]["min"]:
        verdict = VERDICTS["NEUTRAL"]["label"]
        badge = VERDICTS["NEUTRAL"]["badge"]
    elif total_score >= VERDICTS["WEAK"]["min"]:
        verdict = VERDICTS["WEAK"]["label"]
        badge = VERDICTS["WEAK"]["badge"]
    else:
        verdict = VERDICTS["AVOID"]["label"]
        badge = VERDICTS["AVOID"]["badge"]

    # Automated Institutional Trade Plan
    trade_plan = {
        "breakout_entry": round(tech.current_price * 1.002, 2),
        "stop_loss": tech.suggested_stop_loss,
        "target_1": tech.suggested_target_1,
        "target_2": tech.suggested_target_2,
        "risk_reward_1": "1:2.0",
        "risk_reward_2": "1:3.0",
        "supertrend_support": tech.supertrend_val,
        "supertrend_status": tech.supertrend_direction
    }

    return ScoreBreakdown(
        technical_score=round(tech_score, 1),
        fundamental_score=round(fund_score, 1),
        valuation_score=round(val_score, 1),
        momentum_score=round(mom_score, 1),
        total_score=total_score,
        verdict=verdict,
        badge=badge,
        strategies_matched=strategies_matched,
        trade_plan=trade_plan,
        reasons_bullish=bullish_reasons,
        reasons_bearish=bearish_reasons
    )
