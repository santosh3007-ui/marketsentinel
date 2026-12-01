import React, { useState, useEffect } from 'react';
import {
  StyleSheet,
  Text,
  View,
  StatusBar,
  TouchableOpacity,
  ScrollView,
  TextInput,
  Modal,
  ActivityIndicator,
  FlatList,
  Dimensions
} from 'react-native';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import { fetchStockData, fetchIPODataWithMeta, clearBackendCache } from './src/services/api';

const { width } = Dimensions.get('window');

export default function App() {
  const [activeTab, setActiveTab] = useState('screener'); // 'screener', 'strategies', 'ipos', 'formulas'
  const [market, setMarket] = useState('quick');
  const [stocks, setStocks] = useState([]);
  const [ipos, setIpos] = useState([]);
  const [dataSource, setDataSource] = useState('loading'); // 'live', 'cached', 'loading'
  const [ipoSource, setIpoSource] = useState('loading');
  const [lastUpdated, setLastUpdated] = useState(null);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedStock, setSelectedStock] = useState(null);
  const [selectedStrategy, setSelectedStrategy] = useState('all');

  useEffect(() => {
    loadData();
  }, [market]);

  const loadData = async (forceRefresh = false, customTickers = null) => {
    setLoading(true);
    setDataSource('loading');
    try {
      if (forceRefresh) {
        await clearBackendCache();
      }
      const [stockRes, ipoRes] = await Promise.all([
        fetchStockData(market, customTickers),
        fetchIPODataWithMeta()
      ]);
      setStocks(Array.isArray(stockRes?.stocks) ? stockRes.stocks : []);
      setDataSource(stockRes?.source || 'cached');
      setLastUpdated(stockRes?.lastUpdated || ipoRes?.lastUpdated || null);
      setIpos(Array.isArray(ipoRes?.ipos) ? ipoRes.ipos : []);
      setIpoSource(ipoRes?.source || 'cached');
    } catch (err) {
      console.warn('Error loading MarketSentinel data:', err);
      setDataSource('cached');
      setIpoSource('cached');
    } finally {
      setLoading(false);
    }
  };

  const handleCustomScan = () => {
    const q = searchQuery.trim().toUpperCase();
    if (q) {
      loadData(false, q);
    }
  };

  const filteredStocks = stocks.filter(s => {
    // Strategy filter
    if (selectedStrategy !== 'all') {
      const strats = s.score.strategies_matched || [];
      if (!strats.includes(selectedStrategy)) return false;
    }
    // Search query
    if (searchQuery.trim() !== '') {
      const q = searchQuery.toLowerCase();
      return (
        s.ticker.toLowerCase().includes(q) ||
        s.name.toLowerCase().includes(q) ||
        s.market.toLowerCase().includes(q)
      );
    }
    return true;
  });

  return (
    <SafeAreaProvider>
      <SafeAreaView style={styles.container} edges={['top', 'left', 'right', 'bottom']}>
        <StatusBar barStyle="light-content" backgroundColor="#0f1422" />

        {/* Mobile Top Header */}
        <View style={styles.header}>
          <View style={styles.headerTitleRow}>
            <Text style={styles.headerLogo}>🛡️</Text>
            <View>
              <Text style={styles.headerTitle}>MarketSentinel™</Text>
              <Text style={styles.headerSubtitle}>Institutional Quant Screener & IPOs</Text>
            </View>
          </View>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
            <Text
              style={{
                fontSize: 10,
                fontWeight: 'bold',
                paddingHorizontal: 7,
                paddingVertical: 3,
                borderRadius: 6,
                overflow: 'hidden',
                color: dataSource === 'live' ? '#34d399' : '#fbbf24',
                backgroundColor: dataSource === 'live' ? 'rgba(52, 211, 153, 0.15)' : 'rgba(251, 191, 36, 0.15)'
              }}
            >
              {dataSource === 'live' ? '🟢 LIVE' : (dataSource === 'loading' ? '⏳ SYNC' : '🟡 OFFLINE')}
            </Text>
            <TouchableOpacity style={styles.refreshBtn} onPress={() => loadData(true)}>
              <Text style={styles.refreshBtnText}>🔄</Text>
            </TouchableOpacity>
          </View>
        </View>

        {dataSource === 'cached' && !loading && (
          <TouchableOpacity
            onPress={() => loadData(true)}
            style={{ backgroundColor: 'rgba(251, 191, 36, 0.14)', paddingVertical: 6, paddingHorizontal: 14, borderBottomWidth: 1, borderBottomColor: 'rgba(251, 191, 36, 0.25)' }}
          >
            <Text style={{ color: '#fbbf24', fontSize: 11, textAlign: 'center', fontWeight: '600' }}>
              🟡 Showing offline baseline (live server waking up or unreachable) — Tap to retry live feed
            </Text>
          </TouchableOpacity>
        )}

        {/* Main Tab Views */}
        <View style={styles.content}>
          {activeTab === 'screener' && (
            <View style={{ flex: 1 }}>
              {/* Market Selection Pills */}
              <View style={{ height: 50 }}>
                <ScrollView
                  horizontal
                  showsHorizontalScrollIndicator={false}
                  contentContainerStyle={styles.marketPillRow}
                >
                  {[
                    { key: 'quick', label: '🌟 Top' },
                    { key: 'nse', label: '🇮🇳 NSE' },
                    { key: 'bse', label: '🇮🇳 BSE' },
                    { key: 'nasdaq', label: '🇺🇸 NASDAQ' },
                    { key: 'us_all', label: '🇺🇸 S&P 500' }
                  ].map(item => (
                    <TouchableOpacity
                      key={item.key}
                      style={[styles.marketPill, market === item.key && styles.marketPillActive]}
                      onPress={() => setMarket(item.key)}
                    >
                      <Text style={[styles.marketPillText, market === item.key && styles.marketPillTextActive]}>
                        {item.label}
                      </Text>
                    </TouchableOpacity>
                  ))}
                </ScrollView>
              </View>

            {/* Search Input Bar */}
            <View style={styles.searchBar}>
              <Text style={styles.searchIcon}>🔍</Text>
              <TextInput
                style={styles.searchInput}
                placeholder="Filter or live-scan e.g. NVDA, HAL.NS..."
                placeholderTextColor="#64748b"
                value={searchQuery}
                onChangeText={setSearchQuery}
                onSubmitEditing={handleCustomScan}
                returnKeyType="search"
              />
              {searchQuery.length > 0 && (
                <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                  <TouchableOpacity
                    onPress={handleCustomScan}
                    style={{ backgroundColor: '#1e3a8a', paddingHorizontal: 8, paddingVertical: 4, borderRadius: 6 }}
                  >
                    <Text style={{ color: '#93c5fd', fontSize: 11, fontWeight: 'bold' }}>Live Scan</Text>
                  </TouchableOpacity>
                  <TouchableOpacity onPress={() => { setSearchQuery(''); loadData(false); }}>
                    <Text style={{ color: '#94a3b8', paddingRight: 6 }}>✕</Text>
                  </TouchableOpacity>
                </View>
              )}
            </View>

            {/* Stocks List */}
            {loading ? (
              <View style={styles.centerContainer}>
                <ActivityIndicator size="large" color="#38bdf8" />
                <Text style={styles.loadingText}>Running quantitative models...</Text>
              </View>
            ) : (
              <FlatList
                data={filteredStocks}
                keyExtractor={(item) => item.ticker}
                renderItem={({ item, index }) => (
                  <TouchableOpacity
                    style={styles.stockCard}
                    onPress={() => setSelectedStock(item)}
                  >
                    <View style={styles.stockHeader}>
                      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                        <Text style={styles.stockRank}>#{index + 1}</Text>
                        <Text style={styles.stockTicker}>{item.ticker}</Text>
                        <Text style={styles.stockMarket}>{item.market}</Text>
                        {item.technicals.vcp_setup && <Text style={styles.vcpTag}>VCP</Text>}
                        {item.technicals.supertrend_direction === 'BULLISH' ? (
                          <Text style={styles.stBullishTag}>ST 🟢</Text>
                        ) : (
                          <Text style={styles.stBearishTag}>ST 🔴</Text>
                        )}
                      </View>
                      <View style={styles.badgeContainer}>
                        <Text style={getVerdictStyle(item.score.verdict)}>
                          {item.score.badge}
                        </Text>
                      </View>
                    </View>

                    <Text style={styles.stockName} numberOfLines={1}>{item.name}</Text>

                    <View style={styles.stockMetricsRow}>
                      <View>
                        <Text style={styles.metricLabel}>PRICE</Text>
                        <Text style={styles.metricVal}>
                          {item.technicals.currency}{item.technicals.current_price.toLocaleString()}
                        </Text>
                      </View>
                      <View>
                        <Text style={styles.metricLabel}>DAY</Text>
                        <Text style={[styles.metricVal, item.technicals.change_pct >= 0 ? styles.pos : styles.neg]}>
                          {item.technicals.change_pct >= 0 ? '+' : ''}{item.technicals.change_pct}%
                        </Text>
                      </View>
                      <View>
                        <Text style={styles.metricLabel}>RS RATING</Text>
                        <Text style={[styles.metricVal, { color: '#38bdf8' }]}>
                          {item.technicals.rs_rating}/99
                        </Text>
                      </View>
                      <View>
                        <Text style={styles.metricLabel}>PIOTROSKI</Text>
                        <Text style={[styles.metricVal, { color: '#34d399' }]}>
                          {item.fundamentals.piotroski_f_score}/9
                        </Text>
                      </View>
                      <View>
                        <Text style={styles.metricLabel}>SCORE</Text>
                        <Text style={styles.scoreVal}>{item.score.total_score}</Text>
                      </View>
                    </View>
                  </TouchableOpacity>
                )}
              />
            )}
          </View>
        )}

        {/* Strategies Tab */}
        {activeTab === 'strategies' && (
          <ScrollView style={styles.tabScroll}>
            <Text style={styles.sectionHeader}>Institutional Strategies</Text>
            <Text style={styles.sectionSub}>Tap any strategy to instantly filter top candidates</Text>

            {[
              { id: 'MINERVINI_VCP', icon: '🚀', title: 'Minervini VCP & Stage 2', desc: 'Tight volatility contraction with volume dry-up before breakout.' },
              { id: 'SUPERTREND_BULLISH', icon: '🟢', title: 'Supertrend Trend Follower', desc: 'ATR-based trailing breakout support indicator confirmation.' },
              { id: 'MAGIC_FORMULA', icon: '✨', title: 'Joel Greenblatt Magic Formula', desc: 'Ranks top companies by high Earnings Yield (EBIT/EV) + Return on Capital.' },
              { id: 'FORENSIC_CLEAN', icon: '🔎', title: 'Forensic Accounting Clean', desc: 'Passes Beneish M-score & Sloan Accrual manipulation audit.' },
              { id: 'CAN_SLIM_GROWTH', icon: '🔥', title: 'William O\'Neil CAN SLIM', desc: 'High-growth earnings acceleration with institutional backing.' },
              { id: 'DEBT_FREE_COMPOUNDER', icon: '🛡️', title: 'Debt-Free Compounders', desc: 'D/E < 0.15 with ROCE > 18% & high cashflow.' },
              { id: 'BUFFETT_MOAT', icon: '💎', title: 'Buffett Economic Moat', desc: 'ROE > 18%, safe bankruptcy zone, and low leverage.' },
              { id: 'TRENDING_VALUE', icon: '📈', title: 'O\'Shaughnessy Trending Value', desc: 'Cheap valuation multiples confirmed by 6M price momentum.' }
            ].map(s => (
              <TouchableOpacity
                key={s.id}
                style={[styles.strategyCard, selectedStrategy === s.id && styles.strategyCardActive]}
                onPress={() => {
                  setSelectedStrategy(s.id === selectedStrategy ? 'all' : s.id);
                  setActiveTab('screener');
                }}
              >
                <Text style={styles.strategyIcon}>{s.icon}</Text>
                <View style={{ flex: 1 }}>
                  <Text style={styles.strategyTitle}>{s.title}</Text>
                  <Text style={styles.strategyDesc}>{s.desc}</Text>
                </View>
                <Text style={{ color: '#38bdf8', fontSize: 18 }}>→</Text>
              </TouchableOpacity>
            ))}
          </ScrollView>
        )}

        {/* IPOs Tab */}
        {activeTab === 'ipos' && (
          <FlatList
            data={ipos}
            keyExtractor={(item, idx) => `${item.symbol}-${idx}`}
            ListHeaderComponent={() => (
              <View style={{ paddingVertical: 10 }}>
                <Text style={styles.sectionHeader}>IPO Intelligence Pipeline</Text>
                <Text style={styles.sectionSub}>
                  {ipoSource === 'live' ? '🟢 Live Zerodha / NSE • NASDAQ Feed' : '🟡 Cached Snapshot (Tap 🔄 for live)'}
                  {lastUpdated ? ` • ${new Date(lastUpdated).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}` : ''}
                </Text>
              </View>
            )}
            renderItem={({ item }) => (
              <View style={styles.ipoCard}>
                <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 6 }}>
                  <View style={{ flex: 1, marginRight: 8 }}>
                    <Text style={styles.ipoTitle}>{item.company_name}</Text>
                    <Text style={styles.ipoSymbol}>{item.symbol} • {item.market}</Text>
                  </View>
                  <Text style={[styles.statusPill, item.status === 'ACTIVE' ? styles.statusActive : styles.statusUpcoming]}>
                    {item.status}
                  </Text>
                </View>

                <View style={[styles.ipoGrid, { flexWrap: 'wrap', gap: 8 }]}>
                  <View>
                    <Text style={styles.ipoMetaLabel}>DATES</Text>
                    <Text style={styles.ipoMetaVal}>{item.close_date ? `${item.open_date} – ${item.close_date}` : item.open_date}</Text>
                  </View>
                  <View>
                    <Text style={styles.ipoMetaLabel}>PRICE BAND</Text>
                    <Text style={styles.ipoMetaVal}>{item.price_band}</Text>
                  </View>
                  <View>
                    <Text style={styles.ipoMetaLabel}>SIZE</Text>
                    <Text style={styles.ipoMetaVal}>{item.issue_size}</Text>
                  </View>
                  <View>
                    <Text style={styles.ipoMetaLabel}>STATUS / GAIN</Text>
                    <Text style={[styles.ipoMetaVal, { color: '#34d399', fontWeight: 'bold' }]}>
                      {item.listing_gain_pct ? `+${item.listing_gain_pct}% (Listing)` : (item.gmp_premium_pct ? `+${item.gmp_premium_pct}% GMP` : (item.overall_sentiment || 'TBD'))}
                    </Text>
                  </View>
                </View>
              </View>
            )}
          />
        )}

        {/* Formulas Tab */}
        {activeTab === 'formulas' && (
          <ScrollView style={styles.tabScroll}>
            <Text style={styles.sectionHeader}>Institutional Quantitative Formulas</Text>
            <Text style={styles.sectionSub}>Mathematical foundations used across MarketSentinel</Text>

            {[
              {
                title: 'Supertrend & 2x ATR Volatility Trade Plan',
                sub: 'Supertrend(10, 3.0) + Automated Stop Loss & Targets',
                body: 'Calculates dynamic trailing support using 10-period ATR with 3.0 multiplier. Constructs automated trade execution plan: breakout entry (+0.2%), 2x ATR stop loss, and 1:2 and 1:3 profit targets.'
              },
              {
                title: 'Messod Beneish M-Score & Sloan Accruals',
                sub: 'Forensic Accounting & Earnings Quality Audit',
                body: 'Beneish 8-variable model detects earnings manipulation (threshold -1.78). Sloan Accrual Ratio isolates non-cash accounting accruals from actual cash flows (threshold 10%).'
              },
              {
                title: 'Joel Greenblatt Magic Formula',
                sub: 'Earnings Yield (EBIT/EV) + Return on Capital (ROIC)',
                body: 'Identifies excellent companies trading at bargain prices by combining pre-tax earnings yield with capital efficiency.'
              },
              {
                title: 'Mark Minervini Stage 2 & VCP',
                sub: 'Price > 50 > 150 > 200 SMA with Volatility Contraction',
                body: 'Filters for institutional accumulation. Price must trade above upward sloping 200-day SMA, within 25% of 52W high. VCP measures 5-day contraction (<50% of 20-day range) with volume dry-up.'
              },
              {
                title: 'William O\'Neil CAN SLIM (0-7 Criteria)',
                sub: 'EPS Growth + Sales Acceleration + Institutional Ownership',
                body: 'Requires >=20% YoY quarterly earnings growth, >=18% sales growth, near 52-week highs, RVOL >= 1.3x, and RS rating >= 70.'
              },
              {
                title: 'Joseph Piotroski 9-Point F-Score',
                sub: 'Accounting Strength & Forensic Quality',
                body: 'Separates resilient value winners from value traps. 9 points across positive ROA, CFO > Net Income, decreasing debt-to-equity, and expanding margins.'
              },
              {
                title: 'Benjamin Graham Fair Value',
                sub: 'Graham Number = √(22.5 × EPS × BVPS)',
                body: 'Computes intrinsic defensive investor fair value to determine the margin of safety.'
              }
            ].map((f, i) => (
              <View key={i} style={styles.formulaCard}>
                <Text style={styles.formulaTitle}>{f.title}</Text>
                <Text style={styles.formulaSub}>{f.sub}</Text>
                <Text style={styles.formulaBody}>{f.body}</Text>
              </View>
            ))}

            <View style={styles.disclaimerBox}>
              <Text style={styles.disclaimerText}>
                ⚠️ Educational &amp; Research Disclaimer: MarketSentinel provides quantitative market analytics for educational and informational research only. It does not constitute personalized investment advice or an offer to buy or sell any security.
              </Text>
            </View>
          </ScrollView>
        )}
      </View>

      {/* Stock Deep-Dive Modal Sheet */}
      <Modal
        visible={selectedStock !== null}
        animationType="slide"
        transparent={true}
        onRequestClose={() => setSelectedStock(null)}
      >
        <View style={styles.modalBackdrop}>
          <View style={styles.modalSheet}>
            <View style={styles.modalHeader}>
              <View>
                <Text style={styles.modalTitle}>{selectedStock?.name}</Text>
                <Text style={styles.modalSub}>{selectedStock?.ticker} • {selectedStock?.sector} • {selectedStock?.market}</Text>
              </View>
              <TouchableOpacity onPress={() => setSelectedStock(null)} style={styles.modalCloseBtn}>
                <Text style={{ color: '#94a3b8', fontSize: 20 }}>✕</Text>
              </TouchableOpacity>
            </View>

            <ScrollView style={{ padding: 16 }}>
              {/* Score Banner */}
              <View style={styles.scoreBanner}>
                <View>
                  <Text style={{ color: '#94a3b8', fontSize: 12 }}>QUANTITATIVE SCORE</Text>
                  <Text style={{ color: '#f8fafc', fontSize: 28, fontWeight: 'bold' }}>
                    {selectedStock?.score.total_score} <Text style={{ fontSize: 16, color: '#64748b' }}>/ 100</Text>
                  </Text>
                </View>
                <Text style={getVerdictStyle(selectedStock?.score.verdict)}>
                  {selectedStock?.score.badge}
                </Text>
              </View>

              {/* Metric Breakdown Cards */}
              <View style={styles.detailGrid}>
                <View style={styles.detailCard}>
                  <Text style={styles.detailCardTitle}>📐 TECHNICALS</Text>
                  <Text style={styles.detailRow}>RSI (14): <Text style={styles.bold}>{selectedStock?.technicals.rsi_14}</Text></Text>
                  <Text style={styles.detailRow}>RS Rating: <Text style={[styles.bold, { color: '#38bdf8' }]}>{selectedStock?.technicals.rs_rating}/99</Text></Text>
                  <Text style={styles.detailRow}>Supertrend: <Text style={styles.bold}>{selectedStock?.technicals.supertrend_direction === 'BULLISH' ? '🟢 Bullish' : '🔴 Bearish'}</Text></Text>
                  <Text style={styles.detailRow}>Stage 2: <Text style={styles.bold}>{selectedStock?.technicals.minervini_stage_2 ? '🟢 Yes' : 'No'}</Text></Text>
                  <Text style={styles.detailRow}>VCP Setup: <Text style={styles.bold}>{selectedStock?.technicals.vcp_setup ? '🚀 Active' : 'No'}</Text></Text>
                  <Text style={styles.detailRow}>Golden Cross: <Text style={styles.bold}>{selectedStock?.technicals.golden_cross ? '🟢 Yes' : 'No'}</Text></Text>
                </View>

                <View style={styles.detailCard}>
                  <Text style={styles.detailCardTitle}>🏛 FUNDAMENTALS</Text>
                  <Text style={styles.detailRow}>Piotroski: <Text style={[styles.bold, { color: '#34d399' }]}>{selectedStock?.fundamentals.piotroski_f_score}/9</Text></Text>
                  <Text style={styles.detailRow}>CAN SLIM: <Text style={styles.bold}>{selectedStock?.fundamentals.can_slim_score}/7</Text></Text>
                  <Text style={styles.detailRow}>Magic Formula: <Text style={[styles.bold, { color: '#38bdf8' }]}>{selectedStock?.fundamentals.magic_formula_score}/100</Text></Text>
                  <Text style={styles.detailRow}>ROCE: <Text style={styles.bold}>{selectedStock?.fundamentals.roce_pct}%</Text></Text>
                  <Text style={styles.detailRow}>ROE: <Text style={styles.bold}>{selectedStock?.fundamentals.roe_pct}%</Text></Text>
                  <Text style={styles.detailRow}>Debt/Equity: <Text style={styles.bold}>{selectedStock?.fundamentals.debt_to_equity}</Text></Text>
                </View>
              </View>

              {/* Trade Execution Plan & Forensic Audit Cards */}
              <View style={styles.detailGrid}>
                <View style={[styles.detailCard, { borderLeftWidth: 3, borderLeftColor: '#38bdf8' }]}>
                  <Text style={[styles.detailCardTitle, { color: '#38bdf8' }]}>⚡ TRADE PLAN (2x ATR)</Text>
                  <Text style={styles.detailRow}>Entry: <Text style={[styles.bold, { color: '#38bdf8' }]}>{selectedStock?.technicals.currency}{selectedStock?.score.trade_plan?.breakout_entry || selectedStock?.technicals.current_price}</Text></Text>
                  <Text style={styles.detailRow}>Stop Loss: <Text style={[styles.bold, { color: '#f87171' }]}>{selectedStock?.technicals.currency}{selectedStock?.score.trade_plan?.stop_loss || selectedStock?.technicals.suggested_stop_loss}</Text></Text>
                  <Text style={styles.detailRow}>Target 1 (1:2): <Text style={[styles.bold, { color: '#34d399' }]}>{selectedStock?.technicals.currency}{selectedStock?.score.trade_plan?.target_1 || selectedStock?.technicals.suggested_target_1}</Text></Text>
                  <Text style={styles.detailRow}>Target 2 (1:3): <Text style={[styles.bold, { color: '#34d399' }]}>{selectedStock?.technicals.currency}{selectedStock?.score.trade_plan?.target_2 || selectedStock?.technicals.suggested_target_2}</Text></Text>
                  <Text style={styles.detailRow}>ST Support: <Text style={styles.bold}>{selectedStock?.technicals.currency}{selectedStock?.technicals.supertrend_val}</Text></Text>
                </View>

                <View style={[styles.detailCard, { borderLeftWidth: 3, borderLeftColor: '#fbbf24' }]}>
                  <Text style={[styles.detailCardTitle, { color: '#fbbf24' }]}>🔍 FORENSIC AUDIT</Text>
                  <Text style={styles.detailRow}>Beneish M: <Text style={[styles.bold, { color: selectedStock?.fundamentals.earnings_manipulation_risk ? '#f87171' : '#34d399' }]}>{selectedStock?.fundamentals.beneish_m_score ?? 'N/A'}</Text></Text>
                  <Text style={styles.detailRow}>Manip. Risk: <Text style={[styles.bold, { color: selectedStock?.fundamentals.earnings_manipulation_risk ? '#f87171' : '#34d399' }]}>{selectedStock?.fundamentals.earnings_manipulation_risk ? '⚠️ Risk' : '🟢 Clean'}</Text></Text>
                  <Text style={styles.detailRow}>Sloan Ratio: <Text style={[styles.bold, { color: selectedStock?.fundamentals.accrual_anomaly_risk ? '#f87171' : '#34d399' }]}>{selectedStock?.fundamentals.sloan_ratio_pct != null ? selectedStock?.fundamentals.sloan_ratio_pct + '%' : 'N/A'}</Text></Text>
                  <Text style={styles.detailRow}>Accrual Risk: <Text style={[styles.bold, { color: selectedStock?.fundamentals.accrual_anomaly_risk ? '#f87171' : '#34d399' }]}>{selectedStock?.fundamentals.accrual_anomaly_risk ? '⚠️ High' : '🟢 Cash-Backed'}</Text></Text>
                  <Text style={styles.detailRow}>Altman Zone: <Text style={styles.bold}>{selectedStock?.fundamentals.altman_z_zone}</Text></Text>
                </View>
              </View>

              {/* Bullish & Bearish Bullets */}
              <View style={styles.catalystsBox}>
                <Text style={{ color: '#34d399', fontWeight: 'bold', marginBottom: 8 }}>🟢 Bullish Strengths</Text>
                {selectedStock?.score.reasons_bullish.map((r, i) => (
                  <Text key={i} style={styles.catalystText}>• {r}</Text>
                ))}
              </View>

              <View style={styles.catalystsBox}>
                <Text style={{ color: '#f87171', fontWeight: 'bold', marginBottom: 8 }}>🔴 Risk Factors</Text>
                {selectedStock?.score.reasons_bearish.map((r, i) => (
                  <Text key={i} style={styles.catalystText}>• {r}</Text>
                ))}
              </View>

              <View style={[styles.disclaimerBox, { marginBottom: 30 }]}>
                <Text style={styles.disclaimerText}>
                  ⚠️ Educational Research Tool: Quantitative scores and ATR trade levels are algorithmic models for educational research, not personalized financial advice.
                </Text>
              </View>
            </ScrollView>
          </View>
        </View>
      </Modal>

      {/* Bottom Navigation Bar */}
      <View style={styles.bottomNav}>
        {[
          { key: 'screener', icon: '📊', label: 'Screener' },
          { key: 'strategies', icon: '🎯', label: 'Strategies' },
          { key: 'ipos', icon: '🔔', label: 'IPOs' },
          { key: 'formulas', icon: '📚', label: 'Formulas' }
        ].map(tab => (
          <TouchableOpacity
            key={tab.key}
            style={styles.navItem}
            onPress={() => setActiveTab(tab.key)}
          >
            <Text style={[styles.navIcon, activeTab === tab.key && styles.navIconActive]}>
              {tab.icon}
            </Text>
            <Text style={[styles.navLabel, activeTab === tab.key && styles.navLabelActive]}>
              {tab.label}
            </Text>
          </TouchableOpacity>
        ))}
      </View>
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

function getVerdictStyle(verdict = '') {
  if (verdict.includes('STRONG BUY')) return styles.badgeStrongBuy;
  if (verdict.includes('BUY')) return styles.badgeBuy;
  if (verdict.includes('HOLD') || verdict.includes('NEUTRAL')) return styles.badgeHold;
  return styles.badgeAvoid;
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0f1422',
  },
  header: {
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#1e293b',
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: '#131929'
  },
  headerTitleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10
  },
  headerLogo: {
    fontSize: 26
  },
  headerTitle: {
    color: '#38bdf8',
    fontSize: 18,
    fontWeight: 'bold'
  },
  headerSubtitle: {
    color: '#94a3b8',
    fontSize: 11
  },
  refreshBtn: {
    padding: 8
  },
  refreshBtnText: {
    fontSize: 18
  },
  content: {
    flex: 1,
    paddingHorizontal: 14
  },
  marketPillRow: {
    flexDirection: 'row',
    paddingVertical: 10,
    gap: 6
  },
  marketPill: {
    paddingVertical: 6,
    paddingHorizontal: 12,
    backgroundColor: '#1a2238',
    borderRadius: 20,
    borderWidth: 1,
    borderColor: '#263353'
  },
  marketPillActive: {
    backgroundColor: '#1e3a8a',
    borderColor: '#38bdf8'
  },
  marketPillText: {
    color: '#94a3b8',
    fontSize: 12,
    fontWeight: '600'
  },
  marketPillTextActive: {
    color: '#38bdf8'
  },
  searchBar: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#1a2238',
    borderRadius: 10,
    paddingHorizontal: 10,
    borderWidth: 1,
    borderColor: '#263353',
    marginBottom: 10
  },
  searchIcon: {
    marginRight: 6
  },
  searchInput: {
    flex: 1,
    height: 40,
    color: '#f8fafc',
    fontSize: 13
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingTop: 80
  },
  loadingText: {
    color: '#94a3b8',
    marginTop: 12,
    fontSize: 13
  },
  stockCard: {
    backgroundColor: '#1a2238',
    borderWidth: 1,
    borderColor: '#263353',
    borderRadius: 12,
    padding: 14,
    marginBottom: 10
  },
  stockHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 4
  },
  stockRank: {
    color: '#64748b',
    fontWeight: 'bold',
    fontSize: 12
  },
  stockTicker: {
    color: '#f8fafc',
    fontSize: 16,
    fontWeight: 'bold'
  },
  stockMarket: {
    color: '#94a3b8',
    backgroundColor: '#0d1322',
    fontSize: 10,
    paddingHorizontal: 5,
    paddingVertical: 2,
    borderRadius: 4
  },
  vcpTag: {
    color: '#c084fc',
    backgroundColor: 'rgba(168, 85, 247, 0.2)',
    fontSize: 10,
    fontWeight: 'bold',
    paddingHorizontal: 5,
    paddingVertical: 2,
    borderRadius: 4
  },
  stBullishTag: {
    color: '#34d399',
    backgroundColor: 'rgba(52, 211, 153, 0.15)',
    fontSize: 10,
    fontWeight: 'bold',
    paddingHorizontal: 5,
    paddingVertical: 2,
    borderRadius: 4
  },
  stBearishTag: {
    color: '#f87171',
    backgroundColor: 'rgba(248, 113, 113, 0.15)',
    fontSize: 10,
    fontWeight: 'bold',
    paddingHorizontal: 5,
    paddingVertical: 2,
    borderRadius: 4
  },
  stockName: {
    color: '#94a3b8',
    fontSize: 12,
    marginBottom: 10
  },
  stockMetricsRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    backgroundColor: '#111728',
    padding: 8,
    borderRadius: 8
  },
  metricLabel: {
    fontSize: 9,
    color: '#64748b',
    fontWeight: 'bold',
    marginBottom: 2
  },
  metricVal: {
    color: '#f8fafc',
    fontSize: 12,
    fontWeight: '600'
  },
  scoreVal: {
    color: '#34d399',
    fontSize: 14,
    fontWeight: 'bold'
  },
  pos: { color: '#34d399' },
  neg: { color: '#f87171' },
  badgeContainer: {},
  badgeStrongBuy: {
    backgroundColor: 'rgba(52, 211, 153, 0.15)',
    color: '#34d399',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
    fontSize: 11,
    fontWeight: 'bold'
  },
  badgeBuy: {
    backgroundColor: 'rgba(56, 189, 248, 0.15)',
    color: '#38bdf8',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
    fontSize: 11,
    fontWeight: 'bold'
  },
  badgeHold: {
    backgroundColor: 'rgba(251, 191, 36, 0.15)',
    color: '#fbbf24',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
    fontSize: 11,
    fontWeight: 'bold'
  },
  badgeAvoid: {
    backgroundColor: 'rgba(220, 38, 38, 0.2)',
    color: '#f87171',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
    fontSize: 11,
    fontWeight: 'bold'
  },
  tabScroll: {
    flex: 1,
    paddingVertical: 12
  },
  sectionHeader: {
    color: '#f8fafc',
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 4
  },
  sectionSub: {
    color: '#94a3b8',
    fontSize: 12,
    marginBottom: 16
  },
  strategyCard: {
    backgroundColor: '#1a2238',
    borderWidth: 1,
    borderColor: '#263353',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12
  },
  strategyCardActive: {
    borderColor: '#38bdf8',
    backgroundColor: '#192b4f'
  },
  strategyIcon: {
    fontSize: 28
  },
  strategyTitle: {
    color: '#f8fafc',
    fontSize: 15,
    fontWeight: 'bold',
    marginBottom: 2
  },
  strategyDesc: {
    color: '#94a3b8',
    fontSize: 12
  },
  ipoCard: {
    backgroundColor: '#1a2238',
    borderWidth: 1,
    borderColor: '#263353',
    borderRadius: 12,
    padding: 14,
    marginBottom: 10
  },
  ipoTitle: {
    color: '#f8fafc',
    fontSize: 15,
    fontWeight: 'bold'
  },
  ipoSymbol: {
    color: '#38bdf8',
    fontSize: 11,
    marginTop: 2
  },
  statusPill: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 10,
    fontSize: 10,
    fontWeight: 'bold'
  },
  statusActive: {
    backgroundColor: 'rgba(52, 211, 153, 0.2)',
    color: '#34d399'
  },
  statusUpcoming: {
    backgroundColor: 'rgba(251, 191, 36, 0.2)',
    color: '#fbbf24'
  },
  ipoGrid: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    backgroundColor: '#111728',
    padding: 8,
    borderRadius: 8,
    marginTop: 10
  },
  ipoMetaLabel: {
    color: '#64748b',
    fontSize: 9,
    fontWeight: 'bold',
    marginBottom: 2
  },
  ipoMetaVal: {
    color: '#f8fafc',
    fontSize: 11
  },
  formulaCard: {
    backgroundColor: '#1a2238',
    borderWidth: 1,
    borderColor: '#263353',
    borderRadius: 12,
    padding: 16,
    marginBottom: 14
  },
  formulaTitle: {
    color: '#38bdf8',
    fontSize: 15,
    fontWeight: 'bold',
    marginBottom: 2
  },
  formulaSub: {
    color: '#34d399',
    fontSize: 12,
    fontWeight: '600',
    marginBottom: 8
  },
  formulaBody: {
    color: '#cbd5e1',
    fontSize: 12,
    lineHeight: 18
  },
  modalBackdrop: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.7)',
    justifyContent: 'flex-end'
  },
  modalSheet: {
    backgroundColor: '#131929',
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    maxHeight: '85%',
    borderWidth: 1,
    borderColor: '#263353'
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 18,
    borderBottomWidth: 1,
    borderBottomColor: '#1e293b'
  },
  modalTitle: {
    color: '#f8fafc',
    fontSize: 18,
    fontWeight: 'bold'
  },
  modalSub: {
    color: '#94a3b8',
    fontSize: 12,
    marginTop: 2
  },
  modalCloseBtn: {
    padding: 4
  },
  scoreBanner: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: '#1a2238',
    padding: 14,
    borderRadius: 12,
    marginBottom: 14
  },
  detailGrid: {
    flexDirection: 'row',
    gap: 10,
    marginBottom: 14
  },
  detailCard: {
    flex: 1,
    backgroundColor: '#1a2238',
    borderRadius: 10,
    padding: 12,
    borderWidth: 1,
    borderColor: '#263353'
  },
  detailCardTitle: {
    color: '#38bdf8',
    fontSize: 11,
    fontWeight: 'bold',
    marginBottom: 8
  },
  detailRow: {
    color: '#94a3b8',
    fontSize: 12,
    marginBottom: 4
  },
  bold: {
    fontWeight: 'bold',
    color: '#f8fafc'
  },
  catalystsBox: {
    backgroundColor: '#1a2238',
    padding: 14,
    borderRadius: 10,
    marginBottom: 10
  },
  catalystText: {
    color: '#cbd5e1',
    fontSize: 12,
    marginBottom: 4
  },
  disclaimerBox: {
    backgroundColor: 'rgba(251, 191, 36, 0.08)',
    borderWidth: 1,
    borderColor: 'rgba(251, 191, 36, 0.25)',
    borderRadius: 10,
    padding: 12,
    marginBottom: 20
  },
  disclaimerText: {
    color: '#94a3b8',
    fontSize: 11,
    lineHeight: 16
  },
  bottomNav: {
    height: 60,
    backgroundColor: '#131929',
    borderTopWidth: 1,
    borderTopColor: '#1e293b',
    flexDirection: 'row',
    justifyContent: 'space-around',
    alignItems: 'center'
  },
  navItem: {
    alignItems: 'center'
  },
  navIcon: {
    fontSize: 20,
    color: '#64748b'
  },
  navIconActive: {
    transform: [{ scale: 1.15 }]
  },
  navLabel: {
    color: '#64748b',
    fontSize: 10,
    marginTop: 2,
    fontWeight: '600'
  },
  navLabelActive: {
    color: '#38bdf8'
  }
});
