import { INITIAL_STOCKS, INITIAL_IPOS } from '../constants/mockData';

const PRODUCTION_API_URL = 'https://marketsentinel-api-7sp6.onrender.com';

function getApiBaseUrl() {
  // 1. EAS Build / Environment configured HTTPS backend URL
  const configuredUrl = process.env.EXPO_PUBLIC_API_URL;
  if (configuredUrl && typeof configuredUrl === 'string' && !configuredUrl.includes('YOUR_DEPLOYED_BACKEND_URL')) {
    return configuredUrl.replace(/\/+$/, '');
  }

  // 2. When running as a Mobile Web App / PWA, use same-origin if hosted over http/https
  if (typeof window !== 'undefined' && window.location && /^https?:/.test(window.location.origin)) {
    return window.location.origin;
  }

  // 3. Live cloud API URL (works in both Expo Go and standalone App Store builds)
  return PRODUCTION_API_URL;
}

const API_BASE_URL = getApiBaseUrl();
const REQUEST_TIMEOUT_MS = API_BASE_URL.startsWith('https://') ? 25000 : 12000;

export async function clearBackendCache() {
  if (!API_BASE_URL) return;
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 6000);
    await fetch(`${API_BASE_URL}/api/clear_cache`, {
      method: 'POST',
      signal: controller.signal
    });
    clearTimeout(timeoutId);
  } catch (err) {
    // Ignore cache clear failure
  }
}

export async function fetchStockData(market = 'quick', customTickers = null) {
  if (API_BASE_URL) {
    try {
      let url = `${API_BASE_URL}/api/scan?`;
      if (customTickers) {
        url += `tickers=${encodeURIComponent(customTickers)}`;
      } else {
        url += `market=${market}`;
      }

      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

      const resp = await fetch(url, { signal: controller.signal });
      clearTimeout(timeoutId);

      if (resp.ok) {
        const data = await resp.json();
        if (data.status === 'success' && data.stocks && data.stocks.length > 0) {
          return {
            stocks: data.stocks,
            kpis: data.kpis,
            lastUpdated: data.last_updated || null,
            source: 'live'
          };
        }
      }
    } catch (err) {
      // Graceful fallback to offline dataset
    }
  }

  // Fallback to embedded dataset when offline
  let filtered = INITIAL_STOCKS;
  if (market === 'nse' || market === 'bse') {
    filtered = INITIAL_STOCKS.filter(s => s.market === 'NSE' || s.market === 'BSE');
  } else if (market === 'nasdaq' || market === 'us_all') {
    filtered = INITIAL_STOCKS.filter(s => s.market === 'NASDAQ' || s.market === 'NYSE');
  }

  const bullish = filtered.filter(s => s.score.total_score >= 64).length;
  const neutral = filtered.filter(s => s.score.total_score >= 45 && s.score.total_score < 64).length;
  const bearish = filtered.length - bullish - neutral;

  return {
    stocks: filtered,
    kpis: {
      top_stock: filtered[0] || null,
      bullish_count: bullish,
      neutral_count: neutral,
      bearish_count: bearish,
      stage2_count: filtered.filter(s => s.technicals.minervini_stage_2).length,
      elite_f_count: filtered.filter(s => s.fundamentals.piotroski_f_score >= 8).length
    },
    lastUpdated: null,
    source: 'cached'
  };
}

export async function fetchIPODataWithMeta(status = 'all') {
  if (API_BASE_URL) {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
      const resp = await fetch(`${API_BASE_URL}/api/ipos?status=${status}`, { signal: controller.signal });
      clearTimeout(timeoutId);
      if (resp.ok) {
        const data = await resp.json();
        if (data.status === 'success' && data.ipos) {
          return {
            ipos: data.ipos,
            lastUpdated: data.last_updated || null,
            source: 'live'
          };
        }
      }
    } catch (err) {
      // Fallback
    }
  }

  const fallback = status !== 'all'
    ? INITIAL_IPOS.filter(i => i.status.toUpperCase() === status.toUpperCase())
    : INITIAL_IPOS;
  return { ipos: fallback, lastUpdated: null, source: 'cached' };
}

export async function fetchIPOData(status = 'all') {
  const res = await fetchIPODataWithMeta(status);
  return res.ipos;
}

export async function fetchMobileStocks(market = 'quick', customTickers = null) {
  const result = await fetchStockData(market, customTickers);
  return result.stocks || INITIAL_STOCKS;
}

export async function fetchMobileIPOs(status = 'all') {
  const ipos = await fetchIPOData(status);
  return ipos || INITIAL_IPOS;
}
