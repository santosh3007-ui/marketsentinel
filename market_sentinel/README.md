# 🛡️ MarketSentinel™ — Enterprise Market Quantitative Screener & IPO Intelligence

> **Comprehensive automated quantitative screener for Indian (BSE, NSE) and US (NASDAQ, NYSE) equities, powered by Wall Street & Dalal Street institutional investment formulas, plus active & upcoming IPO pipeline tracking.**

---

## 🌟 Key Capabilities

1. **Multi-Market Equities Coverage:**
   - **India (NSE & BSE):** Supports all `.NS` and `.BO` equities (Nifty 50, Sensex 30, Next 50, Midcaps).
   - **United States (NASDAQ & NYSE):** Tech leaders, S&P 500 blue chips, and growth stocks.
   - **Custom Universes:** Analyze any ticker or basket on demand.

2. **Formulas and Studies from Market Legends:**
   - **Mark Minervini’s Stage 2 Trend Template:** Identifies institutional accumulation (Price > 50 > 150 > 200 SMA, slope verification, 52-week high/low proximity).
   - **Joseph Piotroski’s 9-Point F-Score:** Distinguishes resilient value compounders from value traps across profitability, liquidity, and operational efficiency.
   - **Benjamin Graham’s Fair Value & Margin of Safety:** Computes Graham Number $\sqrt{22.5 \times \text{EPS} \times \text{BVPS}}$ and discount/premium.
   - **Peter Lynch’s PEG Ratio:** Uncovers growth at a reasonable price (PEG < 1.0).
   - **Warren Buffett Quality Metrics:** High Return on Equity (ROE > 15%), ultra-low Debt-to-Equity (< 0.5), sustainable positive Free Cash Flow.
   - **J. Welles Wilder’s RSI (14) & Gerald Appel’s MACD:** Pinpoints optimal accumulation zones (RSI 45–68), oversold reversals (<30), and momentum crossovers.
   - **Relative Volume (RVOL) Surge:** Detects high-volume accumulation days ($>1.3\times$ 20-day average volume).

3. **Composite Quantitative Scoring Engine (0 to 100):**
   - **Technicals (35 pts)** + **Fundamentals (35 pts)** + **Valuation (20 pts)** + **Momentum (10 pts)**.
   - Actionable verdicts: `🟢 STRONG BUY`, `🔵 BUY`, `🟡 HOLD`, `🟠 WEAK`, `🔴 AVOID`.

4. **IPO Intelligence & Pipeline Tracker:**
   - Tracks **Upcoming**, **Active / Open**, and **Recently Listed** IPOs for India (NSE/BSE) and US (NASDAQ/NYSE).
   - Reports Price Bands, Issue Size, Listing Dates, and Grey Market Premium (GMP) / Listing Gains sentiment.

5. **Dual Interface:**
   - **Rich Terminal UI:** Interactive, color-coded tables, KPI summary cards, progress bars.
   - **Interactive HTML Executive Dashboard:** Filterable, sortable standalone dashboard saved to `reports/`.

---

## 🚀 Quick Start

### 1. Run Quick Scan (Top 10 Indian + Top 10 US Leaders)
```bash
./run.sh
```

### 2. Screen Specific Market
```bash
# Scan Indian National Stock Exchange (NSE)
./run.sh --market nse

# Scan Bombay Stock Exchange (BSE)
./run.sh --market bse

# Scan US NASDAQ
./run.sh --market nasdaq

# Scan All Supported Markets
./run.sh --market all
```

### 3. Screen Custom Tickers
```bash
./run.sh --tickers "NVDA,AAPL,TCS.NS,RELIANCE.NS,ZOMATO.NS"
```

### 4. Deep-Dive Single Stock Inspection
```bash
./run.sh --inspect RELIANCE.NS
./run.sh --inspect NVDA
```

### 5. IPO Tracking Options
```bash
# View only upcoming IPOs
./run.sh --ipo upcoming

# View active ongoing IPOs
./run.sh --ipo active

# View recently listed IPOs performance
./run.sh --ipo recent
```

### 6. Export to JSON (For Pipelines / Trading Bots)
```bash
./run.sh --market quick --export-json results.json
```

---

## 📐 Architecture

```
market_sentinel/
├── main.py                  # Master CLI entrypoint
├── run.sh                   # One-command executable runner
├── config/
│   ├── settings.py          # Weightings, thresholds, indicator params
│   └── universes.py         # Curated ticker baskets (NSE, BSE, NASDAQ)
├── core/
│   ├── cache.py             # SQLite TTL cache (prevents rate limits)
│   └── logger.py            # Rich logging interface
├── data/
│   ├── provider.py          # Historical data & multi-source financial ingestion
│   ├── scrapers.py          # Web scrapers for NSE/BSE/US IPOs
│   └── ipo_engine.py        # IPO querying and sentiment engine
├── analytics/
│   ├── models.py            # Dataclasses (TechnicalMetrics, FundamentalMetrics, Score)
│   ├── technicals.py        # Minervini, RSI, MACD, Bollinger, RVOL, MAs
│   ├── fundamentals.py      # Piotroski F-Score, Graham Number, Lynch PEG, Altman Z
│   └── scoring.py           # 0-100 composite ranking model
└── ui/
    ├── cli.py               # Terminal color tables, badges, and cards
    └── html_reporter.py     # Standalone executive HTML dashboard generator
```
