import Constants from 'expo-constants';
import { INITIAL_STOCKS, INITIAL_IPOS } from '../constants/mockData';

function getApiBaseUrl() {
  // 1. Production / EAS Build configured HTTPS backend URL
  const configuredUrl = process.env.EXPO_PUBLIC_API_URL;
  if (configuredUrl && typeof configuredUrl === 'string' && !configuredUrl.includes('YOUR_DEPLOYED_BACKEND_URL')) {
    return configuredUrl.replace(/\/+$/, '');
  }

  // 2. Local development (Expo Go / Metro bundler)
  if (typeof __DEV__ !== 'undefined' && __DEV__) {
    try {
      const hostUri = Constants.expoConfig?.hostUri || Constants.manifest2?.extra?.expoGo?.debuggerHost;
      if (hostUri && typeof hostUri === 'string') {
        const host = hostUri.split(':')[0];
        if (host) {
          return `http://${host}:5050`;
        }
      }
    } catch (e) {
      // Fallback to localhost
    }
    return 'http://127.0.0.1:5050';
  }

  // 3. Standalone release without remote backend configured -> immediate offline dataset
  return null;
}

const API_BASE_URL = getApiBaseUrl();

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
      const timeoutId = setTimeout(() => controller.abort(), 5000);

      const resp = await fetch(url, { signal: controller.signal });
      clearTimeout(timeoutId);

      if (resp.ok) {
        const data = await resp.json();
        if (data.status === 'success' && data.stocks && data.stocks.length > 0) {
          return {
            stocks: data.stocks,
            kpis: data.kpis,
            source: 'live'
          };
        }
      }
    } catch (err) {
      // Graceful fallback to rich offline dataset
    }
  }

  // Fallback to embedded high-performance dataset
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
    source: 'cached'
  };
}

export async function fetchIPOData(status = 'all') {
  if (API_BASE_URL) {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 4000);
      const resp = await fetch(`${API_BASE_URL}/api/ipos?status=${status}`, { signal: controller.signal });
      clearTimeout(timeoutId);
      if (resp.ok) {
        const data = await resp.json();
        if (data.status === 'success' && data.ipos) {
          return data.ipos;
        }
      }
    } catch (err) {
      // Fallback
    }
  }

  if (status !== 'all') {
    return INITIAL_IPOS.filter(i => i.status.toUpperCase() === status.toUpperCase());
  }
  return INITIAL_IPOS;
}

export async function fetchMobileStocks(market = 'quick', customTickers = null) {
  const result = await fetchStockData(market, customTickers);
  return result.stocks || INITIAL_STOCKS;
}

export async function fetchMobileIPOs(status = 'all') {
  const ipos = await fetchIPOData(status);
  return ipos || INITIAL_IPOS;
}
