/**
 * MarketSentinel Desktop Frontend Application
 * Interactivity for stock screening, institutional strategies, IPOs, and deep-dive inspections.
 */

let allStocks = [];
let currentFilter = 'all';
let currentStrategy = 'all';
let currentMarket = 'quick';

document.addEventListener('DOMContentLoaded', () => {
    initEventListeners();
    fetchStocks('quick');
    fetchIPOs();
});

function initEventListeners() {
    // Market Selector Pills
    document.querySelectorAll('.market-pill').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.market-pill').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            const market = btn.dataset.market;
            currentMarket = market;
            document.getElementById('customTickersInput').value = '';
            fetchStocks(market);
        });
    });

    // Strategy Quick Filters
    document.querySelectorAll('.strategy-pill').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.strategy-pill').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentStrategy = btn.dataset.strategy;
            renderStockTable();
        });
    });

    // Custom Tickers Scan Button
    document.getElementById('scanBtn').addEventListener('click', () => {
        const custom = document.getElementById('customTickersInput').value.trim();
        if (custom) {
            fetchStocks(null, custom);
        } else {
            fetchStocks(currentMarket);
        }
    });

    document.getElementById('customTickersInput').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            document.getElementById('scanBtn').click();
        }
    });

    // Navigation Tabs
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));

            btn.classList.add('active');
            const targetId = btn.dataset.tab;
            document.getElementById(targetId).classList.add('active');
        });
    });

    // Verdict Filters
    document.querySelectorAll('.filter-pill[data-filter]').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.filter-pill[data-filter]').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentFilter = btn.dataset.filter;
            renderStockTable();
        });
    });

    // Min Score and Max Debt Dropdowns
    document.getElementById('minScoreSelect').addEventListener('change', () => {
        renderStockTable();
    });

    document.getElementById('maxDebtSelect').addEventListener('change', () => {
        renderStockTable();
    });

    // Table search filter
    document.getElementById('tableFilterInput').addEventListener('input', (e) => {
        renderStockTable(e.target.value.toLowerCase());
    });

    // IPO Filters
    document.querySelectorAll('.filter-pill[data-ipo-filter]').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.filter-pill[data-ipo-filter]').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            fetchIPOs(btn.dataset.ipoFilter);
        });
    });

    // Clear Cache Button
    document.getElementById('clearCacheBtn').addEventListener('click', async () => {
        const btn = document.getElementById('clearCacheBtn');
        btn.textContent = '⏳ Fetching live...';
        try {
            await fetch('/api/clear_cache', { method: 'POST' });
            btn.textContent = '✔ Quotes Refreshed';
            setTimeout(() => btn.textContent = '🔄 Refresh Live Quotes', 2000);
            fetchStocks(currentMarket);
            fetchIPOs();
        } catch (err) {
            btn.textContent = '✖ Error';
        }
    });

    // Modal Close
    document.getElementById('closeModalBtn').addEventListener('click', () => {
        document.getElementById('detailModal').classList.add('hidden');
    });

    document.getElementById('detailModal').addEventListener('click', (e) => {
        if (e.target.id === 'detailModal') {
            document.getElementById('detailModal').classList.add('hidden');
        }
    });
}

async function fetchStocks(market = 'quick', customTickers = null) {
    const tableBody = document.getElementById('stocksTableBody');
    tableBody.innerHTML = `
        <tr>
            <td colspan="16" class="loading-cell">
                <div class="loader-container">
                    <div class="spinner"></div>
                    <span>Scanning market quotes & calculating CAN SLIM, VCP, and Piotroski formulas...</span>
                </div>
            </td>
        </tr>
    `;

    const scanBtn = document.getElementById('scanBtn');
    const scanSpinner = document.getElementById('scanSpinner');
    scanSpinner.classList.remove('hidden');

    try {
        let url = `/api/scan?`;
        if (customTickers) {
            url += `tickers=${encodeURIComponent(customTickers)}`;
        } else {
            url += `market=${market}`;
        }

        const resp = await fetch(url);
        const data = await resp.json();

        if (data.status === 'success') {
            allStocks = data.stocks;
            updateKPIs(data.kpis);
            renderStockTable();
        } else {
            tableBody.innerHTML = `<tr><td colspan="16" class="neg" style="text-align: center; padding: 20px;">Failed to scan market. Please check connectivity.</td></tr>`;
        }
    } catch (err) {
        tableBody.innerHTML = `<tr><td colspan="16" class="neg" style="text-align: center; padding: 20px;">Error communicating with MarketSentinel server.</td></tr>`;
    } finally {
        scanSpinner.classList.add('hidden');
    }
}

function updateKPIs(kpis) {
    if (!kpis) return;

    if (kpis.top_stock) {
        document.getElementById('kpiTopTicker').innerHTML = `<span style="color: #34d399;">${kpis.top_stock.ticker}</span> (${kpis.top_stock.market})`;
        document.getElementById('kpiTopScore').innerHTML = `Score: <strong>${kpis.top_stock.score.total_score}/100</strong> • ${kpis.top_stock.score.badge}`;
    }

    document.getElementById('kpiBreadth').innerHTML = `
        <span class="pos">${kpis.bullish_count} Bullish</span> / <span class="neg">${kpis.bearish_count} Avoid</span>
    `;
    document.getElementById('kpiBreadthDesc').textContent = `${kpis.neutral_count} Neutral/Hold out of ${allStocks.length} stocks`;

    document.getElementById('kpiStage2').innerHTML = `<span style="color: #38bdf8;">${kpis.stage2_count} Setups</span>`;
    document.getElementById('kpiEliteF').innerHTML = `<span style="color: #fbbf24;">${kpis.elite_f_count} Stocks</span>`;
}

function renderStockTable(searchQuery = '') {
    const tableBody = document.getElementById('stocksTableBody');
    if (!allStocks || allStocks.length === 0) {
        tableBody.innerHTML = `<tr><td colspan="16" style="text-align: center; padding: 20px; color: #94a3b8;">No stocks found matching criteria.</td></tr>`;
        return;
    }

    let filtered = allStocks;

    // Filter by Strategy
    if (currentStrategy !== 'all') {
        filtered = filtered.filter(s => {
            const strats = s.score.strategies_matched || [];
            return strats.includes(currentStrategy);
        });
    }

    // Filter by Verdict
    if (currentFilter !== 'all') {
        filtered = filtered.filter(s => s.score.verdict.toUpperCase().includes(currentFilter.toUpperCase()));
    }

    // Filter by Min Score
    const minScore = parseFloat(document.getElementById('minScoreSelect').value) || 0;
    if (minScore > 0) {
        filtered = filtered.filter(s => s.score.total_score >= minScore);
    }

    // Filter by Max Debt/Equity
    const maxDebt = parseFloat(document.getElementById('maxDebtSelect').value) || 999;
    if (maxDebt < 999) {
        filtered = filtered.filter(s => s.fundamentals.debt_to_equity !== null && s.fundamentals.debt_to_equity <= maxDebt);
    }

    // Search query
    if (searchQuery) {
        filtered = filtered.filter(s => 
            s.ticker.toLowerCase().includes(searchQuery) ||
            s.name.toLowerCase().includes(searchQuery) ||
            s.sector.toLowerCase().includes(searchQuery) ||
            s.market.toLowerCase().includes(searchQuery)
        );
    }

    if (filtered.length === 0) {
        tableBody.innerHTML = `<tr><td colspan="16" style="text-align: center; padding: 20px; color: #94a3b8;">No stocks match the selected strategy or filters.</td></tr>`;
        return;
    }

    let rowsHtml = '';
    filtered.forEach((s, idx) => {
        const score = s.score.total_score;
        let badgeClass = 'badge-hold';
        if (score >= 78) badgeClass = 'badge-strong-buy';
        else if (score >= 64) badgeClass = 'badge-buy';
        else if (score >= 45) badgeClass = 'badge-hold';
        else if (score >= 30) badgeClass = 'badge-weak';
        else badgeClass = 'badge-avoid';

        const chg = s.technicals.change_pct;
        const chgClass = chg > 0 ? 'pos' : (chg < 0 ? 'neg' : '');
        const chgSign = chg > 0 ? '+' : '';

        // Minervini / VCP tags
        let trendTag = '<span style="color: #64748b;">Consolidating</span>';
        if (s.technicals.minervini_stage_2) {
            trendTag = `<span class="stage2-tag">Stage 2 🚀</span>`;
            if (s.technicals.vcp_setup) {
                trendTag += `<span class="vcp-tag">VCP</span>`;
            }
        } else if (s.technicals.vcp_setup) {
            trendTag = `<span class="vcp-tag">VCP Setup</span>`;
        } else if (s.technicals.trend_verdict.includes('UPTREND')) {
            trendTag = `<span style="color: #34d399;">Uptrend ↗</span>`;
        }

        // Supertrend
        let stHtml = '<span style="color: #64748b;">-</span>';
        if (s.technicals.supertrend_direction === 'BULLISH') {
            stHtml = `<span style="color: #34d399; font-weight: 600;">🟢 Bullish (${s.technicals.currency}${s.technicals.supertrend_val})</span>`;
        } else if (s.technicals.supertrend_direction === 'BEARISH') {
            stHtml = `<span style="color: #f87171; font-weight: 600;">🔴 Bearish (${s.technicals.currency}${s.technicals.supertrend_val})</span>`;
        }

        // RS rating color
        const rsVal = s.technicals.rs_rating || 50;
        let rsColor = '#94a3b8';
        if (rsVal >= 80) rsColor = '#34d399';
        else if (rsVal >= 65) rsColor = '#38bdf8';
        else if (rsVal < 35) rsColor = '#f87171';

        // CAN SLIM pill
        const canSlimVal = s.fundamentals.can_slim_score || 0;
        const canSlimColor = canSlimVal >= 5 ? '#34d399' : (canSlimVal >= 3 ? '#fbbf24' : '#64748b');

        // Piotroski
        const fScore = s.fundamentals.piotroski_f_score;
        let fColor = '#fbbf24';
        if (fScore >= 8) fColor = '#34d399';
        else if (fScore >= 6) fColor = '#38bdf8';
        else if (fScore <= 3) fColor = '#f87171';

        // ROCE
        const roceVal = s.fundamentals.roce_pct !== null ? `${s.fundamentals.roce_pct}%` : '-';
        const roceClass = s.fundamentals.roce_pct && s.fundamentals.roce_pct >= 18 ? 'pos' : '';

        // Debt/Equity
        const deVal = s.fundamentals.debt_to_equity !== null ? s.fundamentals.debt_to_equity : '-';
        const deClass = s.fundamentals.debt_to_equity !== null && s.fundamentals.debt_to_equity <= 0.2 ? 'pos' : '';

        rowsHtml += `
            <tr onclick="openDeepDive('${s.ticker}')">
                <td><strong>#${idx + 1}</strong></td>
                <td><strong style="color: #f8fafc;">${s.ticker}</strong></td>
                <td><span style="color: #cbd5e1;">${s.name.substring(0, 20)}</span></td>
                <td><span class="market-tag">${s.market}</span></td>
                <td><strong>${s.technicals.currency}${s.technicals.current_price.toLocaleString()}</strong></td>
                <td class="${chgClass}">${chgSign}${chg}%</td>
                <td><span class="rs-score" style="color: ${rsColor};">${rsVal}</span></td>
                <td>${stHtml}</td>
                <td>${trendTag}</td>
                <td><span class="canslim-pill" style="color: ${canSlimColor}; border-color: ${canSlimColor}40;">${canSlimVal}/7</span></td>
                <td><strong style="color: ${fColor};">${fScore}/9</strong></td>
                <td class="${roceClass}"><strong>${roceVal}</strong></td>
                <td class="${deClass}">${deVal}</td>
                <td>
                    <div class="score-cell">
                        <strong>${score}</strong>
                        <div class="score-bar-bg">
                            <div class="score-bar-fill" style="width: ${score}%;"></div>
                        </div>
                    </div>
                </td>
                <td><span class="${badgeClass}">${s.score.verdict}</span></td>
                <td><button class="btn-inspect" onclick="event.stopPropagation(); openDeepDive('${s.ticker}')">Inspect</button></td>
            </tr>
        `;
    });

    tableBody.innerHTML = rowsHtml;
}

function openDeepDive(ticker) {
    const stock = allStocks.find(s => s.ticker === ticker);
    if (!stock) return;

    document.getElementById('modalStockName').innerHTML = `${stock.name} (<span style="color: #38bdf8;">${stock.ticker}</span>)`;
    document.getElementById('modalStockSector').textContent = `${stock.sector} • ${stock.industry} • ${stock.market}`;

    const bullishList = stock.score.reasons_bullish.map(r => `
        <div class="catalyst-item pos">
            <span>✔</span>
            <span>${r}</span>
        </div>
    `).join('') || '<div style="color: #64748b;">No strong bullish catalysts identified.</div>';

    const bearishList = stock.score.reasons_bearish.map(r => `
        <div class="catalyst-item neg">
            <span>✖</span>
            <span>${r}</span>
        </div>
    `).join('') || '<div style="color: #64748b;">No major warning flags detected.</div>';

    const stratsMatched = stock.score.strategies_matched.map(st => `
        <span class="strategy-pill active" style="font-size: 11px; padding: 3px 8px;">${st.replace(/_/g, ' ')}</span>
    `).join(' ') || '<span style="color: #64748b;">General Quantitative Candidate</span>';

    const contentHtml = `
        <div style="margin-bottom: 14px;">
            <div style="font-size: 11px; color: #94a3b8; margin-bottom: 6px; text-transform: uppercase; font-weight: bold;">Institutional Strategies Matched:</div>
            <div style="display: flex; gap: 6px; flex-wrap: wrap;">
                ${stratsMatched}
            </div>
        </div>

        <div class="deepdive-grid">
            <div class="deepdive-panel">
                <h4>📐 Technicals & Momentum (Minervini / O'Neil)</h4>
                <div class="metric-row"><span>Current Price:</span> <strong>${stock.technicals.currency}${stock.technicals.current_price} (${stock.technicals.change_pct}%)</strong></div>
                <div class="metric-row"><span>Minervini Stage 2:</span> <strong>${stock.technicals.minervini_stage_2 ? '🟢 Verified Stage 2' : '🟡 Neutral / Consolidating'}</strong></div>
                <div class="metric-row"><span>VCP Setup (Volatility Contraction):</span> <strong>${stock.technicals.vcp_setup ? '🚀 Active VCP Contraction' : 'No'}</strong></div>
                <div class="metric-row"><span>Relative Strength Rating (0-99):</span> <strong style="color: #38bdf8;">${stock.technicals.rs_rating}/99</strong></div>
                <div class="metric-row"><span>Golden Cross (50/200 EMA):</span> <strong>${stock.technicals.golden_cross ? '🟢 Active' : '🔴 Inactive'}</strong></div>
                <div class="metric-row"><span>RSI (14-Period):</span> <strong>${stock.technicals.rsi_14} (${stock.technicals.rsi_signal})</strong></div>
                <div class="metric-row"><span>Relative Volume (RVOL):</span> <strong>${stock.technicals.rvol}x 20-Day Avg</strong></div>
                <div class="metric-row"><span>Distance to 52W High:</span> <strong>${stock.technicals.dist_52w_high_pct}%</strong></div>
            </div>

            <div class="deepdive-panel">
                <h4>🏛 Fundamentals & Quality (CAN SLIM / Buffett / Piotroski)</h4>
                <div class="metric-row"><span>CAN SLIM Growth Match:</span> <strong style="color: #fbbf24;">${stock.fundamentals.can_slim_score} / 7 Criteria</strong></div>
                <div class="metric-row"><span>Piotroski F-Score:</span> <strong style="color: #34d399;">${stock.fundamentals.piotroski_f_score} / 9 (Financial Health)</strong></div>
                <div class="metric-row"><span>ROCE / Capital Efficiency:</span> <strong>${stock.fundamentals.roce_pct ? stock.fundamentals.roce_pct + '%' : 'N/A'}</strong></div>
                <div class="metric-row"><span>Return on Equity (ROE):</span> <strong>${stock.fundamentals.roe_pct ? stock.fundamentals.roe_pct + '%' : 'N/A'}</strong></div>
                <div class="metric-row"><span>Debt-to-Equity:</span> <strong style="color: ${stock.fundamentals.debt_to_equity <= 0.2 ? '#34d399' : '#f8fafc'};">${stock.fundamentals.debt_to_equity !== null ? stock.fundamentals.debt_to_equity : 'N/A'}</strong></div>
                <div class="metric-row"><span>EV / EBITDA Multiple:</span> <strong>${stock.fundamentals.ev_to_ebitda || 'N/A'}</strong></div>
                <div class="metric-row"><span>Free Cash Flow Yield:</span> <strong>${stock.fundamentals.fcf_yield_pct ? stock.fundamentals.fcf_yield_pct + '%' : 'N/A'}</strong></div>
                <div class="metric-row"><span>Peter Lynch PEG:</span> <strong>${stock.fundamentals.peg_ratio || 'N/A'}</strong></div>
                <div class="metric-row"><span>Graham Margin of Safety:</span> <strong>${stock.fundamentals.graham_discount_pct !== null ? stock.fundamentals.graham_discount_pct + '%' : 'N/A'}</strong></div>
                <div class="metric-row"><span>Altman Z Distress Zone:</span> <strong>${stock.fundamentals.altman_z_zone}</strong></div>
            </div>
        </div>

        <div class="deepdive-panel" style="margin-bottom: 16px;">
            <h4>🎯 Composite Institutional Rating</h4>
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                <span style="font-size: 14px; font-weight: 700;">Quant Score: ${stock.score.total_score} / 100</span>
                <span class="badge-buy" style="font-size: 13px;">${stock.score.badge}</span>
            </div>
            <div style="font-size: 12px; color: #94a3b8; display: flex; gap: 16px; margin-top: 6px; flex-wrap: wrap;">
                <span>Technicals: <strong>${stock.score.technical_score}/35</strong></span>
                <span>Fundamentals: <strong>${stock.score.fundamental_score}/35</strong></span>
                <span>Valuation: <strong>${stock.score.valuation_score}/20</strong></span>
                <span>Momentum: <strong>${stock.score.momentum_score}/10</strong></span>
            </div>
        </div>

        <div class="deepdive-grid">
            <div class="deepdive-panel" style="border-left: 3px solid #38bdf8;">
                <h4 style="color: #38bdf8;">⚡ Automated Trade Execution Plan (2x ATR System)</h4>
                <div class="metric-row"><span>Breakout Entry:</span> <strong style="color: #38bdf8;">${stock.technicals.currency}${stock.score.trade_plan ? stock.score.trade_plan.breakout_entry : stock.technicals.current_price}</strong></div>
                <div class="metric-row"><span>Volatility Stop Loss (2x ATR):</span> <strong style="color: #f87171;">${stock.technicals.currency}${stock.score.trade_plan ? stock.score.trade_plan.stop_loss : stock.technicals.suggested_stop_loss}</strong></div>
                <div class="metric-row"><span>Target 1 (1:2.0 Risk/Reward):</span> <strong style="color: #34d399;">${stock.technicals.currency}${stock.score.trade_plan ? stock.score.trade_plan.target_1 : stock.technicals.suggested_target_1}</strong></div>
                <div class="metric-row"><span>Target 2 (1:3.0 Runner):</span> <strong style="color: #34d399;">${stock.technicals.currency}${stock.score.trade_plan ? stock.score.trade_plan.target_2 : stock.technicals.suggested_target_2}</strong></div>
                <div class="metric-row"><span>Supertrend Line (10, 3.0):</span> <strong>${stock.technicals.currency}${stock.technicals.supertrend_val} (${stock.technicals.supertrend_direction})</strong></div>
                <div class="metric-row"><span>ATR Volatility (14-period):</span> <strong>${stock.technicals.currency}${stock.technicals.atr_14}</strong></div>
            </div>

            <div class="deepdive-panel" style="border-left: 3px solid #fbbf24;">
                <h4 style="color: #fbbf24;">🔍 Forensic Accounting & Earnings Quality Audit</h4>
                <div class="metric-row"><span>Beneish M-Score:</span> <strong style="color: ${stock.fundamentals.earnings_manipulation_risk ? '#f87171' : '#34d399'};">${stock.fundamentals.beneish_m_score !== null ? stock.fundamentals.beneish_m_score : 'N/A'} (${stock.fundamentals.earnings_manipulation_risk ? '⚠️ Manipulation Risk' : '🟢 Clean Audit'})</strong></div>
                <div class="metric-row"><span>Sloan Accrual Ratio:</span> <strong style="color: ${stock.fundamentals.accrual_anomaly_risk ? '#f87171' : '#34d399'};">${stock.fundamentals.sloan_ratio_pct !== null ? stock.fundamentals.sloan_ratio_pct + '%' : 'N/A'} (${stock.fundamentals.accrual_anomaly_risk ? '⚠️ Accrual Overhang' : '🟢 Cash-Backed'})</strong></div>
                <div class="metric-row"><span>Greenblatt Magic Formula:</span> <strong style="color: #38bdf8;">${stock.fundamentals.magic_formula_score}/100 (EY + ROC)</strong></div>
                <div class="metric-row"><span>O'Shaughnessy Value:</span> <strong>${stock.fundamentals.trending_value_score}/100</strong></div>
                <div class="metric-row"><span>Altman Z Distress Zone:</span> <strong>${stock.fundamentals.altman_z_zone}</strong></div>
            </div>
        </div>

        <div class="deepdive-grid">
            <div class="catalysts-box">
                <h4 style="color: #34d399;">🟢 Bullish Institutional Catalysts</h4>
                ${bullishList}
            </div>
            <div class="catalysts-box">
                <h4 style="color: #f87171;">🔴 Risk Factors & Cautions</h4>
                ${bearishList}
            </div>
        </div>
    `;

    document.getElementById('modalContent').innerHTML = contentHtml;
    document.getElementById('detailModal').classList.remove('hidden');
}

async function fetchIPOs(status = 'all') {
    const tableBody = document.getElementById('iposTableBody');
    tableBody.innerHTML = `<tr><td colspan="9" style="text-align: center; padding: 20px;">Fetching IPO pipeline...</td></tr>`;

    try {
        const resp = await fetch(`/api/ipos?status=${status}`);
        const data = await resp.json();

        if (data.status === 'success' && data.ipos.length > 0) {
            let html = '';
            data.ipos.forEach(ipo => {
                let statusBadge = '<span style="color: #fbbf24;">⏳ UPCOMING</span>';
                if (ipo.status === 'ACTIVE') statusBadge = '<span class="pos">🟢 OPEN / ACTIVE</span>';
                else if (ipo.status === 'RECENTLY_LISTED') statusBadge = '<span style="color: #38bdf8;">✔ LISTED</span>';

                let gainHtml = '<span style="color: #64748b;">TBD</span>';
                if (ipo.listing_gain_pct !== null) {
                    const sign = ipo.listing_gain_pct > 0 ? '+' : '';
                    const col = ipo.listing_gain_pct > 0 ? 'pos' : 'neg';
                    gainHtml = `<span class="${col}">${sign}${ipo.listing_gain_pct}% (Listing)</span>`;
                } else if (ipo.gmp_premium_pct !== null) {
                    const sign = ipo.gmp_premium_pct > 0 ? '+' : '';
                    gainHtml = `<span class="pos">${sign}${ipo.gmp_premium_pct}% (GMP)</span>`;
                } else if (ipo.listing_date) {
                    gainHtml = `<span style="color: #94a3b8;">List: ${ipo.listing_date}</span>`;
                }

                let sentimentBadge = `<span class="badge-buy">${ipo.overall_sentiment}</span>`;
                if (ipo.overall_sentiment.includes('VERY BULLISH')) {
                    sentimentBadge = `<span class="badge-strong-buy">🚀 ${ipo.overall_sentiment}</span>`;
                } else if (ipo.overall_sentiment.includes('CAUTION')) {
                    sentimentBadge = `<span class="badge-avoid">🔴 ${ipo.overall_sentiment}</span>`;
                } else if (ipo.overall_sentiment.includes('NEUTRAL')) {
                    sentimentBadge = `<span class="badge-hold">⏳ ${ipo.overall_sentiment}</span>`;
                }

                const dateLabel = ipo.close_date ? `${ipo.open_date} to ${ipo.close_date}` : ipo.open_date;

                html += `
                    <tr>
                        <td><strong>${ipo.company_name}</strong></td>
                        <td><span style="color: #38bdf8; font-weight: 600;">${ipo.symbol}</span></td>
                        <td><span class="market-tag">${ipo.market}</span></td>
                        <td>${statusBadge}</td>
                        <td>${dateLabel}</td>
                        <td>${ipo.issue_size}</td>
                        <td>${ipo.price_band}</td>
                        <td>${gainHtml}</td>
                        <td>${sentimentBadge}</td>
                    </tr>
                `;
            });
            tableBody.innerHTML = html;
        } else {
            tableBody.innerHTML = `<tr><td colspan="9" style="text-align: center; padding: 20px;">No IPOs found for this filter.</td></tr>`;
        }
    } catch (err) {
        tableBody.innerHTML = `<tr><td colspan="9" class="neg" style="text-align: center; padding: 20px;">Failed to load IPO records.</td></tr>`;
    }
}
