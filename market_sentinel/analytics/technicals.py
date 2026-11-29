"""
Technical Analysis Engine
Implements: Supertrend (10, 3.0), ATR (14) Volatility Trade Plan,
Minervini Stage 2 & VCP, Wilder RSI, Gerald Appel MACD, and Bollinger Bands.
"""
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, Tuple
from config.settings import TECHNICAL_PARAMS
from analytics.models import TechnicalMetrics

def compute_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    high = df['High']
    low = df['Low']
    close = df['Close']
    prev_close = close.shift(1)

    tr1 = high - low
    tr2 = (high - prev_close).abs()
    tr3 = (low - prev_close).abs()

    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.rolling(window=period).mean()
    return atr.fillna(tr.expanding().mean())

def compute_supertrend(df: pd.DataFrame, period: int = 10, multiplier: float = 3.0) -> Tuple[float, str]:
    """
    Computes standard Supertrend (Period 10, Multiplier 3.0).
    Returns (current_supertrend_price, "BULLISH" | "BEARISH").
    """
    if len(df) < period + 2:
        return float(df['Close'].iloc[-1]), "BULLISH"

    high = df['High']
    low = df['Low']
    close = df['Close']

    atr = compute_atr(df, period=period)
    hl2 = (high + low) / 2.0

    basic_upper = hl2 + (multiplier * atr)
    basic_lower = hl2 - (multiplier * atr)

    final_upper = basic_upper.copy()
    final_lower = basic_lower.copy()
    trend = pd.Series(1, index=df.index)

    for i in range(1, len(df)):
        # Final Upper Band
        if basic_upper.iloc[i] < final_upper.iloc[i-1] or close.iloc[i-1] > final_upper.iloc[i-1]:
            final_upper.iloc[i] = basic_upper.iloc[i]
        else:
            final_upper.iloc[i] = final_upper.iloc[i-1]

        # Final Lower Band
        if basic_lower.iloc[i] > final_lower.iloc[i-1] or close.iloc[i-1] < final_lower.iloc[i-1]:
            final_lower.iloc[i] = basic_lower.iloc[i]
        else:
            final_lower.iloc[i] = final_lower.iloc[i-1]

        # Trend direction
        if close.iloc[i] > final_upper.iloc[i-1]:
            trend.iloc[i] = 1
        elif close.iloc[i] < final_lower.iloc[i-1]:
            trend.iloc[i] = -1
        else:
            trend.iloc[i] = trend.iloc[i-1]

    current_trend = "BULLISH" if trend.iloc[-1] == 1 else "BEARISH"
    current_supertrend = float(final_lower.iloc[-1] if current_trend == "BULLISH" else final_upper.iloc[-1])

    return round(current_supertrend, 2), current_trend

def compute_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
    delta = prices.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)

    avg_gain = gain.ewm(alpha=1/period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1/period, min_periods=period, adjust=False).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50.0)

def compute_macd(prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    ema_fast = prices.ewm(span=fast, adjust=False).mean()
    ema_slow = prices.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    macd_hist = macd_line - signal_line
    return macd_line, signal_line, macd_hist

def compute_bollinger_bands(prices: pd.Series, period: int = 20, std_dev: float = 2.0):
    sma = prices.rolling(window=period).mean()
    rstd = prices.rolling(window=period).std()
    upper = sma + (rstd * std_dev)
    lower = sma - (rstd * std_dev)
    pct_b = (prices - lower) / (upper - lower).replace(0, np.nan)
    return upper, sma, lower, pct_b.fillna(0.5)

def compute_rs_rating(close: pd.Series) -> int:
    if len(close) < 63:
        return 50

    p_now = close.iloc[-1]
    p_q1 = close.iloc[-63] if len(close) >= 63 else close.iloc[0]
    p_q2 = close.iloc[-126] if len(close) >= 126 else p_q1
    p_q3 = close.iloc[-189] if len(close) >= 189 else p_q2
    p_q4 = close.iloc[-252] if len(close) >= 252 else p_q3

    ret_q1 = (p_now - p_q1) / p_q1
    ret_q2 = (p_now - p_q2) / p_q2
    ret_q3 = (p_now - p_q3) / p_q3
    ret_q4 = (p_now - p_q4) / p_q4

    weighted_perf = (0.4 * ret_q1) + (0.2 * ret_q2) + (0.2 * ret_q3) + (0.2 * ret_q4)
    raw_rs = int(50 + (weighted_perf * 100))
    return int(min(99, max(1, raw_rs)))

def analyze_technicals(df: pd.DataFrame, currency: str = "$") -> Optional[TechnicalMetrics]:
    if df is None or len(df) < 30:
        return None

    close = df['Close']
    high = df['High'] if 'High' in df.columns else close
    low = df['Low'] if 'Low' in df.columns else close
    volume = df['Volume'] if 'Volume' in df.columns else pd.Series(np.ones(len(df)))

    # Moving averages
    sma_20 = close.rolling(20).mean().iloc[-1]
    sma_50 = close.rolling(50).mean().iloc[-1] if len(close) >= 50 else sma_20
    sma_150 = close.rolling(150).mean().iloc[-1] if len(close) >= 150 else sma_50
    sma_200 = close.rolling(200).mean().iloc[-1] if len(close) >= 200 else sma_150
    ema_50 = close.ewm(span=50, adjust=False).mean().iloc[-1]
    ema_200 = close.ewm(span=200, adjust=False).mean().iloc[-1] if len(close) >= 200 else ema_50

    # 200 SMA slope
    sma_200_series = close.rolling(200).mean() if len(close) >= 200 else close.rolling(len(close)).mean()
    sma_200_trending_up = False
    if len(sma_200_series) >= 25 and not pd.isna(sma_200_series.iloc[-1]) and not pd.isna(sma_200_series.iloc[-20]):
        sma_200_trending_up = sma_200_series.iloc[-1] >= sma_200_series.iloc[-20]

    # Supertrend (10, 3.0)
    supertrend_val, supertrend_dir = compute_supertrend(df, period=10, multiplier=3.0)

    # ATR (14) & Automated Trade Plan
    atr_series = compute_atr(df, period=14)
    current_atr = float(round(atr_series.iloc[-1], 2)) if not pd.isna(atr_series.iloc[-1]) else float(round(close.iloc[-1] * 0.02, 2))

    current_price = float(close.iloc[-1])
    # 2x ATR Stop Loss
    stop_loss = float(round(max(0.01, current_price - (2.0 * current_atr)), 2))
    risk_amount = current_price - stop_loss
    # 1:2 and 1:3 Risk/Reward Targets
    target_1 = float(round(current_price + (2.0 * risk_amount), 2))
    target_2 = float(round(current_price + (3.0 * risk_amount), 2))

    # RSI
    rsi_series = compute_rsi(close, TECHNICAL_PARAMS['rsi_period'])
    current_rsi = float(rsi_series.iloc[-1])

    # MACD
    macd_line, macd_sig, macd_hist = compute_macd(
        close,
        TECHNICAL_PARAMS['macd_fast'],
        TECHNICAL_PARAMS['macd_slow'],
        TECHNICAL_PARAMS['macd_signal']
    )
    cur_macd = float(macd_line.iloc[-1])
    cur_sig = float(macd_sig.iloc[-1])
    cur_hist = float(macd_hist.iloc[-1])
    prev_hist = float(macd_hist.iloc[-2]) if len(macd_hist) > 1 else cur_hist

    # Bollinger Bands
    bb_up, bb_mid, bb_low, pct_b = compute_bollinger_bands(
        close,
        TECHNICAL_PARAMS['bb_period'],
        TECHNICAL_PARAMS['bb_std']
    )
    cur_bb_up = float(bb_up.iloc[-1])
    cur_bb_mid = float(bb_mid.iloc[-1])
    cur_bb_low = float(bb_low.iloc[-1])
    cur_pct_b = float(pct_b.iloc[-1])

    prev_price = float(close.iloc[-2]) if len(close) > 1 else current_price
    change_pct = ((current_price - prev_price) / prev_price) * 100.0

    current_vol = int(volume.iloc[-1]) if not pd.isna(volume.iloc[-1]) else 0
    avg_vol_20 = int(volume.rolling(20).mean().iloc[-1]) if len(volume) >= 20 and not pd.isna(volume.rolling(20).mean().iloc[-1]) else current_vol
    rvol = round(current_vol / avg_vol_20, 2) if avg_vol_20 > 0 else 1.0

    volume_dryup = bool(current_vol < (0.6 * avg_vol_20))

    # 52-week High and Low
    lookback_52w = min(252, len(close))
    high_52w = float(high.iloc[-lookback_52w:].max())
    low_52w = float(low.iloc[-lookback_52w:].min())
    dist_high_pct = ((high_52w - current_price) / high_52w) * 100.0
    dist_low_pct = ((current_price - low_52w) / low_52w) * 100.0

    # Minervini Stage 2
    minervini_pass = (
        current_price > sma_150 and
        current_price > sma_200 and
        sma_150 > sma_200 and
        sma_200_trending_up and
        sma_50 > sma_150 and
        current_price > sma_50 and
        dist_low_pct >= 25.0 and
        dist_high_pct <= 25.0
    )

    # VCP Detection
    vcp_setup = False
    if len(close) >= 20:
        high_20 = float(high.iloc[-20:].max())
        low_20 = float(low.iloc[-20:].min())
        range_20_pct = (high_20 - low_20) / high_20 if high_20 > 0 else 1.0

        high_5 = float(high.iloc[-5:].max())
        low_5 = float(low.iloc[-5:].min())
        range_5_pct = (high_5 - low_5) / high_5 if high_5 > 0 else 1.0

        if range_5_pct <= (0.55 * range_20_pct) and range_5_pct <= 0.08 and current_price >= sma_50:
            vcp_setup = True

    rs_rating = compute_rs_rating(close)
    golden_cross = (ema_50 > ema_200)

    # Signal Labels
    if current_rsi < TECHNICAL_PARAMS['rsi_oversold']:
        rsi_signal = "OVERSOLD (Rebound Zone)"
    elif current_rsi > TECHNICAL_PARAMS['rsi_overbought']:
        rsi_signal = "OVERBOUGHT (High Risk)"
    elif TECHNICAL_PARAMS['rsi_bullish_min'] <= current_rsi <= TECHNICAL_PARAMS['rsi_bullish_max']:
        rsi_signal = "BULLISH_MOMENTUM"
    else:
        rsi_signal = "NEUTRAL"

    if cur_hist > 0 and prev_hist <= 0:
        macd_signal_label = "BULLISH_CROSSOVER"
    elif cur_hist < 0 and prev_hist >= 0:
        macd_signal_label = "BEARISH_CROSSOVER"
    elif cur_hist > 0 and cur_hist > prev_hist:
        macd_signal_label = "BULLISH_ACCELERATION"
    elif cur_hist < 0 and cur_hist < prev_hist:
        macd_signal_label = "BEARISH_ACCELERATION"
    else:
        macd_signal_label = "CONSOLIDATION"

    # Overall Trend Verdict
    if minervini_pass and golden_cross and current_price > sma_50 and supertrend_dir == "BULLISH":
        trend_verdict = "STRONG_STAGE_2_UPTREND"
    elif current_price > sma_50 and current_price > sma_200:
        trend_verdict = "UPTREND"
    elif current_price < sma_50 and current_price < sma_200:
        trend_verdict = "DOWNTREND"
    else:
        trend_verdict = "SIDEWAYS / CONSOLIDATION"

    return TechnicalMetrics(
        current_price=float(round(current_price, 2)),
        currency=str(currency),
        change_pct=float(round(change_pct, 2)),
        sma_20=float(round(sma_20, 2)),
        sma_50=float(round(sma_50, 2)),
        sma_150=float(round(sma_150, 2)),
        sma_200=float(round(sma_200, 2)),
        ema_50=float(round(ema_50, 2)),
        ema_200=float(round(ema_200, 2)),
        rsi_14=float(round(current_rsi, 1)),
        macd_line=float(round(cur_macd, 2)),
        macd_signal=float(round(cur_sig, 2)),
        macd_hist=float(round(cur_hist, 2)),
        bb_upper=float(round(cur_bb_up, 2)),
        bb_middle=float(round(cur_bb_mid, 2)),
        bb_lower=float(round(cur_bb_low, 2)),
        bb_pct_b=float(round(cur_pct_b, 2)),
        volume=int(current_vol),
        avg_volume_20=int(avg_vol_20),
        rvol=float(rvol),
        high_52w=float(round(high_52w, 2)),
        low_52w=float(round(low_52w, 2)),
        dist_52w_high_pct=float(round(dist_high_pct, 1)),
        dist_52w_low_pct=float(round(dist_low_pct, 1)),
        minervini_stage_2=bool(minervini_pass),
        vcp_setup=bool(vcp_setup),
        volume_dryup=bool(volume_dryup),
        rs_rating=int(rs_rating),
        supertrend_val=float(supertrend_val),
        supertrend_direction=str(supertrend_dir),
        atr_14=float(current_atr),
        suggested_stop_loss=float(stop_loss),
        suggested_target_1=float(target_1),
        suggested_target_2=float(target_2),
        golden_cross=bool(golden_cross),
        rsi_signal=str(rsi_signal),
        macd_signal_label=str(macd_signal_label),
        trend_verdict=str(trend_verdict),
    )
