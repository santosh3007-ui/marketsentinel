"""
HTML Executive Dashboard Generator for MarketSentinel
Creates a standalone, interactive, responsive HTML report with charts, badges, and filters.
"""
from pathlib import Path
from typing import List
from datetime import datetime
from analytics.models import StockReport, IPORecord
from config.settings import REPORTS_DIR

def generate_html_report(
    reports: List[StockReport],
    ipos: List[IPORecord],
    output_path: Path = None
) -> Path:
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = REPORTS_DIR / f"market_sentinel_report_{timestamp}.html"

    # Pre-calculations for KPI cards
    sorted_reports = sorted(reports, key=lambda x: x.score.total_score, reverse=True)
    top_stock = sorted_reports[0] if sorted_reports else None
    bullish_count = sum(1 for r in reports if r.score.total_score >= 64)
    neutral_count = sum(1 for r in reports if 45 <= r.score.total_score < 64)
    bearish_count = sum(1 for r in reports if r.score.total_score < 45)

    stage_2_count = sum(1 for r in reports if r.technicals.minervini_stage_2)
    elite_f_score_count = sum(1 for r in reports if r.fundamentals.piotroski_f_score >= 8)

    # Build Stock Rows HTML
    stock_rows = ""
    for idx, r in enumerate(sorted_reports, start=1):
        score = r.score.total_score
        if score >= 78:
            badge_class = "badge-strong-buy"
        elif score >= 64:
            badge_class = "badge-buy"
        elif score >= 45:
            badge_class = "badge-hold"
        elif score >= 30:
            badge_class = "badge-weak"
        else:
            badge_class = "badge-avoid"

        chg = r.technicals.change_pct
        chg_class = "pos" if chg > 0 else ("neg" if chg < 0 else "neutral")
        chg_sign = "+" if chg > 0 else ""

        stage2_badge = '<span class="tag-stage2">Stage 2 🚀</span>' if r.technicals.minervini_stage_2 else '<span class="tag-gray">No</span>'

        f_score = r.fundamentals.piotroski_f_score
        f_badge_class = "f-elite" if f_score >= 8 else ("f-good" if f_score >= 6 else ("f-weak" if f_score <= 3 else "f-neutral"))

        stock_rows += f"""
        <tr>
            <td><strong>#{idx}</strong></td>
            <td>
                <strong>{r.ticker}</strong><br>
                <small class="text-muted">{r.name[:24]}</small>
            </td>
            <td><span class="badge-market">{r.market}</span></td>
            <td><strong>{r.technicals.currency}{r.technicals.current_price:,.2f}</strong></td>
            <td class="{chg_class}">{chg_sign}{chg}%</td>
            <td>{stage2_badge}</td>
            <td>{r.technicals.rsi_14}</td>
            <td><span class="f-score {f_badge_class}">{f_score}/9</span></td>
            <td>{r.fundamentals.peg_ratio or '-'}</td>
            <td>
                <div class="score-container">
                    <strong>{score}</strong>
                    <div class="score-bar"><div class="score-fill" style="width: {score}%;"></div></div>
                </div>
            </td>
            <td><span class="verdict-badge {badge_class}">{r.score.verdict}</span></td>
        </tr>
        """

    # Build IPO Rows HTML
    ipo_rows = ""
    for ipo in ipos:
        status_class = "status-active" if ipo.status == "ACTIVE" else ("status-upcoming" if ipo.status == "UPCOMING" else "status-listed")

        gain_str = "-"
        if ipo.listing_gain_pct is not None:
            gain_sign = "+" if ipo.listing_gain_pct > 0 else ""
            gain_str = f'<span class="pos">{gain_sign}{ipo.listing_gain_pct}% (Listing)</span>'
        elif ipo.gmp_premium_pct is not None:
            gmp_sign = "+" if ipo.gmp_premium_pct > 0 else ""
            gain_str = f'<span class="pos">{gmp_sign}{ipo.gmp_premium_pct}% (GMP)</span>'

        sentiment_class = "badge-buy" if "BULLISH" in ipo.overall_sentiment else ("badge-avoid" if "CAUTION" in ipo.overall_sentiment else "badge-hold")

        ipo_rows += f"""
        <tr>
            <td><strong>{ipo.company_name}</strong><br><small class="text-muted">{ipo.symbol}</small></td>
            <td><span class="badge-market">{ipo.market}</span></td>
            <td><span class="status-pill {status_class}">{ipo.status}</span></td>
            <td>{ipo.open_date} to {ipo.close_date or 'TBD'}</td>
            <td>{ipo.issue_size}</td>
            <td>{ipo.price_band}</td>
            <td>{gain_str}</td>
            <td><span class="verdict-badge {sentiment_class}">{ipo.overall_sentiment}</span></td>
        </tr>
        """

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MarketSentinel | Quantitative Screener & IPO Intelligence</title>
    <style>
        :root {{
            --bg-color: #0b0f19;
            --card-bg: #151d30;
            --card-border: #24304f;
            --text-main: #f3f4f6;
            --text-muted: #9ca3af;
            --accent-blue: #3b82f6;
            --accent-green: #10b981;
            --accent-yellow: #f59e0b;
            --accent-red: #ef4444;
            --accent-purple: #8b5cf6;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: var(--bg-color);
            color: var(--text-main);
            margin: 0;
            padding: 24px;
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 20px;
            border-bottom: 1px solid var(--card-border);
            margin-bottom: 24px;
        }}
        .header h1 {{
            margin: 0;
            font-size: 26px;
            font-weight: 700;
            letter-spacing: -0.5px;
            color: #60a5fa;
        }}
        .header .meta {{
            color: var(--text-muted);
            font-size: 14px;
        }}
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 16px;
            margin-bottom: 28px;
        }}
        .kpi-card {{
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 10px;
            padding: 18px;
        }}
        .kpi-title {{
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: var(--text-muted);
            margin-bottom: 8px;
        }}
        .kpi-value {{
            font-size: 26px;
            font-weight: bold;
            margin-bottom: 4px;
        }}
        .kpi-sub {{
            font-size: 12px;
            color: var(--text-muted);
        }}
        .section-title {{
            font-size: 20px;
            font-weight: 600;
            margin: 32px 0 16px 0;
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: var(--card-bg);
            border-radius: 10px;
            overflow: hidden;
            border: 1px solid var(--card-border);
            margin-bottom: 32px;
        }}
        th, td {{
            padding: 12px 14px;
            text-align: left;
            border-bottom: 1px solid var(--card-border);
            font-size: 14px;
        }}
        th {{
            background: #1c2742;
            color: #93c5fd;
            font-weight: 600;
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        tr:hover {{
            background: #1b253d;
        }}
        .pos {{ color: var(--accent-green); font-weight: 600; }}
        .neg {{ color: var(--accent-red); font-weight: 600; }}
        .score-container {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        .score-bar {{
            flex: 1;
            height: 6px;
            background: #2d3b5e;
            border-radius: 3px;
            overflow: hidden;
        }}
        .score-fill {{
            height: 100%;
            background: linear-gradient(90deg, #3b82f6, #10b981);
        }}
        .verdict-badge {{
            display: inline-block;
            padding: 4px 8px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: bold;
        }}
        .badge-strong-buy {{ background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid #059669; }}
        .badge-buy {{ background: rgba(59, 130, 246, 0.2); color: #60a5fa; border: 1px solid #2563eb; }}
        .badge-hold {{ background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid #d97706; }}
        .badge-weak {{ background: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid #dc2626; }}
        .badge-avoid {{ background: rgba(220, 38, 38, 0.3); color: #fca5a5; border: 1px solid #b91c1c; }}
        .badge-market {{
            background: #232f4c;
            color: #cbd5e1;
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
        }}
        .tag-stage2 {{
            background: rgba(16, 185, 129, 0.2);
            color: #34d399;
            padding: 3px 6px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
        }}
        .tag-gray {{
            color: var(--text-muted);
            font-size: 12px;
        }}
        .f-score {{
            font-weight: bold;
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 12px;
        }}
        .f-elite {{ background: rgba(16, 185, 129, 0.25); color: #34d399; }}
        .f-good {{ background: rgba(59, 130, 246, 0.25); color: #60a5fa; }}
        .f-neutral {{ background: rgba(245, 158, 11, 0.25); color: #fbbf24; }}
        .f-weak {{ background: rgba(239, 68, 68, 0.25); color: #f87171; }}
        .status-pill {{
            padding: 3px 8px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 600;
        }}
        .status-active {{ background: #065f46; color: #6ee7b7; }}
        .status-upcoming {{ background: #78350f; color: #fde68a; }}
        .status-listed {{ background: #1e3a8a; color: #bfdbfe; }}
        .studies-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
            gap: 16px;
            margin-top: 24px;
        }}
        .study-box {{
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 8px;
            padding: 16px;
        }}
        .study-box h4 {{
            margin: 0 0 8px 0;
            color: #93c5fd;
        }}
        .study-box p {{
            margin: 0;
            font-size: 13px;
            color: var(--text-muted);
            line-height: 1.5;
        }}
    </style>
</head>
<body>
    <div class="header">
        <div>
            <h1>MarketSentinel™ Quantitative Screener & IPO Intelligence</h1>
            <div class="meta">Multi-Market Coverage: National Stock Exchange (NSE) • Bombay Stock Exchange (BSE) • NASDAQ • NYSE</div>
        </div>
        <div class="meta">Generated: {datetime.now().strftime('%b %d, %Y - %H:%M:%S')}</div>
    </div>

    <!-- KPI Summary Grid -->
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-title">🌟 Top Quantitative Pick</div>
            <div class="kpi-value" style="color: #34d399;">{top_stock.ticker if top_stock else 'N/A'}</div>
            <div class="kpi-sub">Score: {top_stock.score.total_score if top_stock else 0}/100 • {top_stock.score.verdict if top_stock else ''}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">📊 Market Breadth</div>
            <div class="kpi-value"><span class="pos">{bullish_count} Bullish</span> / <span class="neg">{bearish_count} Avoid</span></div>
            <div class="kpi-sub">{neutral_count} Neutral/Hold out of {len(reports)} stocks</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">🚀 Minervini Stage 2 Breakouts</div>
            <div class="kpi-value" style="color: #60a5fa;">{stage_2_count} Stocks</div>
            <div class="kpi-sub">Price > 50 > 150 > 200 SMA (Uptrend)</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">💎 Elite Balance Sheets</div>
            <div class="kpi-value" style="color: #f59e0b;">{elite_f_score_count} Stocks</div>
            <div class="kpi-sub">Piotroski F-Score >= 8/9</div>
        </div>
    </div>

    <!-- Stock Rankings Table -->
    <div class="section-title">📊 Stock Screener Rankings (BSE, NSE, NASDAQ)</div>
    <table>
        <thead>
            <tr>
                <th>Rank</th>
                <th>Ticker & Name</th>
                <th>Market</th>
                <th>Price</th>
                <th>Day %</th>
                <th>Minervini Trend</th>
                <th>RSI (14)</th>
                <th>Piotroski</th>
                <th>PEG</th>
                <th>Quant Score</th>
                <th>Verdict</th>
            </tr>
        </thead>
        <tbody>
            {stock_rows}
        </tbody>
    </table>

    <!-- IPO Intelligence Table -->
    <div class="section-title">🔔 IPO Intelligence & Pipeline (India & US)</div>
    <table>
        <thead>
            <tr>
                <th>Company & Symbol</th>
                <th>Market</th>
                <th>Status</th>
                <th>Dates</th>
                <th>Issue Size</th>
                <th>Price Band</th>
                <th>GMP / Listing Gain</th>
                <th>Expert Sentiment</th>
            </tr>
        </thead>
        <tbody>
            {ipo_rows}
        </tbody>
    </table>

    <!-- Financial Studies Reference -->
    <div class="section-title">📚 Expert Share Market Studies & Formulas Applied</div>
    <div class="studies-grid">
        <div class="study-box">
            <h4>Mark Minervini's Stage 2 Trend Template</h4>
            <p>Identifies institutional accumulation. Checks if Price > 50-day, 150-day, and 200-day SMAs; 200 SMA slope is upward; and stock is within 25% of 52-week highs and >25% above 52-week lows.</p>
        </div>
        <div class="study-box">
            <h4>Joseph Piotroski's 9-Point F-Score</h4>
            <p>Separates value winners from value traps. Measures 9 criteria across profitability (ROA, OCF), leverage/liquidity (D/E, Current ratio, no dilution), and operating efficiency (Gross margin, asset turnover).</p>
        </div>
        <div class="study-box">
            <h4>Benjamin Graham's Value & Margin of Safety</h4>
            <p>Calculates the Graham Number = √(22.5 × EPS × BVPS). Tests whether defensive investors have adequate margin of safety against price volatility.</p>
        </div>
        <div class="study-box">
            <h4>Peter Lynch's Fair Value & PEG Ratio</h4>
            <p>Compares Price-to-Earnings with forward growth rates. A PEG &lt; 1.0 indicates rapid earnings growth acquired at an attractive discount.</p>
        </div>
        <div class="study-box">
            <h4>J. Welles Wilder's RSI (14) & Relative Volume</h4>
            <p>Gauges internal momentum and institutional presence. Highlights accumulation zones (RSI 45-68) vs exhaustion (&gt;72) and detects volume surge breakouts (&gt;1.3x RVOL).</p>
        </div>
        <div class="study-box">
            <h4>Gerald Appel's MACD & Bollinger Bands</h4>
            <p>Confirms directional acceleration via MACD histogram expansion and monitors volatility breakouts using Bollinger %B band penetrations.</p>
        </div>
    </div>
</body>
</html>
"""
    output_path.write_text(html_content, encoding="utf-8")
    
    # Also save as latest_market_report.html for easy access
    latest_path = REPORTS_DIR / "latest_market_report.html"
    latest_path.write_text(html_content, encoding="utf-8")
    
    return output_path
