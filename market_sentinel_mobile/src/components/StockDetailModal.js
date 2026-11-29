import React from 'react';
import { View, Text, Modal, StyleSheet, ScrollView, TouchableOpacity } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

export default function StockDetailModal({ visible, stock, onClose }) {
  if (!stock) return null;

  const { ticker, name, market, sector, industry, technicals, fundamentals, score } = stock;
  const isPos = technicals.change_pct >= 0;

  return (
    <Modal visible={visible} animationType="slide" transparent={true} onRequestClose={onClose}>
      <View style={styles.modalOverlay}>
        <SafeAreaView style={styles.modalContainer}>
          {/* Header */}
          <View style={styles.header}>
            <View style={{ flex: 1 }}>
              <View style={styles.titleRow}>
                <Text style={styles.ticker}>{ticker}</Text>
                <View style={styles.marketBadge}>
                  <Text style={styles.marketText}>{market}</Text>
                </View>
              </View>
              <Text style={styles.name}>{name}</Text>
              <Text style={styles.sectorText}>{sector} • {industry}</Text>
            </View>
            <TouchableOpacity onPress={onClose} style={styles.closeBtn}>
              <Text style={styles.closeBtnText}>✕</Text>
            </TouchableOpacity>
          </View>

          <ScrollView style={styles.content} showsVerticalScrollIndicator={false}>
            {/* Price & Verdict Hero Card */}
            <View style={styles.heroCard}>
              <View>
                <Text style={styles.priceLabel}>Current Price</Text>
                <Text style={styles.priceText}>{technicals.currency}{technicals.current_price.toLocaleString()}</Text>
                <Text style={[styles.changeText, { color: isPos ? '#34d399' : '#f87171' }]}>
                  {isPos ? '+' : ''}{technicals.change_pct}%
                </Text>
              </View>
              <View style={styles.verdictBox}>
                <Text style={styles.scoreText}>{score.total_score}</Text>
                <Text style={styles.scoreMax}>/ 100</Text>
                <Text style={styles.verdictBadge}>{score.verdict}</Text>
              </View>
            </View>

            {/* Matched Strategies */}
            {score.strategies_matched && score.strategies_matched.length > 0 && (
              <View style={styles.section}>
                <Text style={styles.sectionTitle}>🎯 Matched Institutional Strategies</Text>
                <View style={styles.chipContainer}>
                  {score.strategies_matched.map((strat, i) => (
                    <View key={i} style={styles.strategyChip}>
                      <Text style={styles.strategyChipText}>{strat.replace(/_/g, ' ')}</Text>
                    </View>
                  ))}
                </View>
              </View>
            )}

            {/* Technical Indicators Panel */}
            <View style={styles.panel}>
              <Text style={styles.panelTitle}>📐 Technicals & Momentum (Minervini / O'Neil)</Text>
              <View style={styles.row}>
                <Text style={styles.label}>Minervini Stage 2:</Text>
                <Text style={[styles.val, { color: technicals.minervini_stage_2 ? '#34d399' : '#94a3b8' }]}>
                  {technicals.minervini_stage_2 ? '🟢 Verified Stage 2' : 'Consolidating'}
                </Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>VCP Setup (Contraction):</Text>
                <Text style={[styles.val, { color: technicals.vcp_setup ? '#c084fc' : '#94a3b8' }]}>
                  {technicals.vcp_setup ? '🚀 Active VCP' : 'No'}
                </Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>Relative Strength (RS):</Text>
                <Text style={[styles.val, { color: '#38bdf8' }]}>{technicals.rs_rating} / 99</Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>RSI (14-Period):</Text>
                <Text style={styles.val}>{technicals.rsi_14} ({technicals.rsi_signal})</Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>MACD Momentum:</Text>
                <Text style={styles.val}>{technicals.macd_signal_label}</Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>Relative Volume (RVOL):</Text>
                <Text style={styles.val}>{technicals.rvol}x 20-Day Avg</Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>Distance to 52W High:</Text>
                <Text style={styles.val}>{technicals.dist_52w_high_pct}%</Text>
              </View>
            </View>

            {/* Fundamentals Panel */}
            <View style={styles.panel}>
              <Text style={styles.panelTitle}>🏛 Fundamentals & Quality (Piotroski / Buffett)</Text>
              <View style={styles.row}>
                <Text style={styles.label}>CAN SLIM Score:</Text>
                <Text style={[styles.val, { color: '#fbbf24' }]}>{fundamentals.can_slim_score} / 7 Criteria</Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>Piotroski F-Score:</Text>
                <Text style={[styles.val, { color: '#34d399' }]}>{fundamentals.piotroski_f_score} / 9 (Financial Health)</Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>ROCE (Capital Efficiency):</Text>
                <Text style={styles.val}>{fundamentals.roce_pct ? `${fundamentals.roce_pct}%` : 'N/A'}</Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>Return on Equity (ROE):</Text>
                <Text style={styles.val}>{fundamentals.roe_pct ? `${fundamentals.roe_pct}%` : 'N/A'}</Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>Debt-to-Equity:</Text>
                <Text style={[styles.val, { color: fundamentals.debt_to_equity <= 0.2 ? '#34d399' : '#f8fafc' }]}>
                  {fundamentals.debt_to_equity !== null ? fundamentals.debt_to_equity : 'N/A'}
                </Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>EV / EBITDA:</Text>
                <Text style={styles.val}>{fundamentals.ev_to_ebitda || 'N/A'}</Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>Peter Lynch PEG:</Text>
                <Text style={styles.val}>{fundamentals.peg_ratio || 'N/A'}</Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>Free Cash Flow Yield:</Text>
                <Text style={styles.val}>{fundamentals.fcf_yield_pct ? `${fundamentals.fcf_yield_pct}%` : 'N/A'}</Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>Graham Margin of Safety:</Text>
                <Text style={styles.val}>{fundamentals.graham_discount_pct !== null ? `${fundamentals.graham_discount_pct}%` : 'N/A'}</Text>
              </View>
              <View style={styles.row}>
                <Text style={styles.label}>Altman Z Safety Zone:</Text>
                <Text style={[styles.val, { color: fundamentals.altman_z_zone === 'SAFE' ? '#34d399' : '#f87171' }]}>
                  {fundamentals.altman_z_zone}
                </Text>
              </View>
            </View>

            {/* Bullish & Bearish Reasons */}
            <View style={styles.catalystsCard}>
              <Text style={styles.catalystHeaderGreen}>🟢 Bullish Catalysts & Moat</Text>
              {score.reasons_bullish.map((r, i) => (
                <Text key={i} style={styles.bulletItem}>✔ {r}</Text>
              ))}

              <Text style={[styles.catalystHeaderRed, { marginTop: 14 }]}>🔴 Risk Factors & Cautions</Text>
              {score.reasons_bearish.map((r, i) => (
                <Text key={i} style={styles.bulletItem}>✖ {r}</Text>
              ))}
            </View>

            <View style={{ height: 40 }} />
          </ScrollView>
        </SafeAreaView>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.85)',
    justifyContent: 'flex-end',
  },
  modalContainer: {
    backgroundColor: '#131929',
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    maxHeight: '92%',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    padding: 18,
    borderBottomWidth: 1,
    borderBottomColor: '#263353',
    alignItems: 'center',
  },
  titleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  ticker: {
    fontSize: 22,
    fontWeight: 'bold',
    color: '#38bdf8',
  },
  marketBadge: {
    backgroundColor: '#1e293b',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
  },
  marketText: {
    fontSize: 11,
    fontWeight: '700',
    color: '#94a3b8',
  },
  name: {
    fontSize: 15,
    fontWeight: '600',
    color: '#f8fafc',
    marginTop: 2,
  },
  sectorText: {
    fontSize: 12,
    color: '#64748b',
    marginTop: 2,
  },
  closeBtn: {
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: '#1e293b',
    alignItems: 'center',
    justifyContent: 'center',
  },
  closeBtnText: {
    color: '#94a3b8',
    fontSize: 16,
    fontWeight: 'bold',
  },
  content: {
    padding: 16,
  },
  heroCard: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    backgroundColor: '#1a2238',
    padding: 16,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#263353',
    marginBottom: 16,
  },
  priceLabel: {
    fontSize: 12,
    color: '#94a3b8',
    textTransform: 'uppercase',
  },
  priceText: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#f8fafc',
    marginVertical: 2,
  },
  changeText: {
    fontSize: 14,
    fontWeight: '700',
  },
  verdictBox: {
    alignItems: 'flex-end',
    justifyContent: 'center',
  },
  scoreText: {
    fontSize: 26,
    fontWeight: 'bold',
    color: '#38bdf8',
  },
  scoreMax: {
    fontSize: 11,
    color: '#64748b',
  },
  verdictBadge: {
    marginTop: 4,
    fontSize: 11,
    fontWeight: '700',
    backgroundColor: '#1e3a8a',
    color: '#93c5fd',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
  },
  section: {
    marginBottom: 16,
  },
  sectionTitle: {
    fontSize: 13,
    fontWeight: '700',
    color: '#94a3b8',
    marginBottom: 8,
    textTransform: 'uppercase',
  },
  chipContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 6,
  },
  strategyChip: {
    backgroundColor: '#1e293b',
    borderWidth: 1,
    borderColor: '#38bdf8',
    paddingHorizontal: 10,
    paddingVertical: 5,
    borderRadius: 14,
  },
  strategyChipText: {
    fontSize: 11,
    fontWeight: '700',
    color: '#38bdf8',
  },
  panel: {
    backgroundColor: '#1a2238',
    borderRadius: 12,
    padding: 14,
    borderWidth: 1,
    borderColor: '#263353',
    marginBottom: 14,
  },
  panelTitle: {
    fontSize: 13,
    fontWeight: '700',
    color: '#38bdf8',
    marginBottom: 10,
    textTransform: 'uppercase',
  },
  row: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: 6,
    borderBottomWidth: 1,
    borderBottomColor: '#202b45',
  },
  label: {
    fontSize: 13,
    color: '#94a3b8',
  },
  val: {
    fontSize: 13,
    fontWeight: '600',
    color: '#f8fafc',
  },
  catalystsCard: {
    backgroundColor: '#1a2238',
    borderRadius: 12,
    padding: 14,
    borderWidth: 1,
    borderColor: '#263353',
    marginBottom: 20,
  },
  catalystHeaderGreen: {
    fontSize: 13,
    fontWeight: '700',
    color: '#34d399',
    marginBottom: 8,
    textTransform: 'uppercase',
  },
  catalystHeaderRed: {
    fontSize: 13,
    fontWeight: '700',
    color: '#f87171',
    marginBottom: 8,
    textTransform: 'uppercase',
  },
  bulletItem: {
    fontSize: 12,
    color: '#cbd5e1',
    lineHeight: 18,
    marginBottom: 4,
  },
});
