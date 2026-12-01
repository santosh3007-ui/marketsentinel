"""
MarketSentinel Desktop Web Application Backend
Serves the interactive macOS dashboard and provides real-time quantitative screening APIs.
"""
import sys
import os
import webbrowser
import concurrent.futures
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_from_directory

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from config.universes import UNIVERSES, MARKET_META
from data.provider import data_provider
from data.ipo_engine import ipo_engine
from core.cache import cache

app = Flask(__name__, template_folder="templates", static_folder="static")

@app.after_request
def add_cors_headers(response):
    """Allow mobile and web clients to fetch market endpoints across origins."""
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    return response

@app.route("/")
def index():
    return render_template("index.html")

MOBILE_PWA_DIR = BASE_DIR / "static" / "mobile_pwa"

@app.route("/mobile")
@app.route("/mobile/")
def mobile_pwa():
    return send_from_directory(str(MOBILE_PWA_DIR), "index.html")

@app.route("/mobile/manifest.json")
def mobile_pwa_manifest():
    return send_from_directory(str(MOBILE_PWA_DIR), "manifest.json", mimetype="application/manifest+json")

@app.route("/_expo/<path:filename>")
def mobile_pwa_expo_assets(filename):
    return send_from_directory(str(MOBILE_PWA_DIR / "_expo"), filename)

@app.route("/favicon.ico")
def favicon():
    return send_from_directory(str(MOBILE_PWA_DIR), "favicon.ico")

@app.route("/api/health")
def health_check():
    return jsonify({"status": "ok", "service": "MarketSentinel", "version": "2.0"})

@app.route("/privacy")
def privacy_policy():
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Privacy Policy - MarketSentinel</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0f1422; color: #e2e8f0; max-width: 760px; margin: 40px auto; padding: 0 20px; line-height: 1.6; }
    h1, h2 { color: #38bdf8; }
    .card { background: #1a2238; border: 1px solid #263353; border-radius: 12px; padding: 24px; }
  </style>
</head>
<body>
  <div class="card">
    <h1>Privacy Policy for MarketSentinel</h1>
    <p><strong>Effective Date:</strong> November 29, 2026</p>
    <p>MarketSentinel ("the App") is committed to protecting your privacy.</p>
    <h2>1. Information Collection</h2>
    <p>MarketSentinel does not require user accounts, logins, or social logins to access market screens and analytics. The App does NOT collect, store, or sell personal financial data, brokerage account credentials, or payment information.</p>
    <h2>2. Network &amp; Analytics</h2>
    <p>The App connects to public financial endpoints and the MarketSentinel API solely to retrieve stock quotes, IPO calendars, and quantitative indicators. No personal user data is transmitted to third parties.</p>
    <h2>3. Device Permissions</h2>
    <p>The App requires only standard network connectivity permissions to retrieve market data. No access to camera, microphone, contacts, location, or biometric data is requested or stored.</p>
    <h2>4. Educational Disclaimer</h2>
    <p>MarketSentinel is an educational and analytical research tool. It does not provide personalized investment advice or recommendations to buy or sell any security.</p>
    <h2>5. Contact &amp; Support</h2>
    <p>For support or privacy inquiries, contact <a href="mailto:support@marketsentinel.app" style="color:#38bdf8;">support@marketsentinel.app</a>.</p>
  </div>
</body>
</html>"""

@app.route("/api/universes")
def get_universes():
    return jsonify({
        "universes": list(UNIVERSES.keys()),
        "meta": MARKET_META
    })

@app.route("/api/scan")
def scan_stocks():
    market = request.args.get("market", "quick")
    custom_tickers = request.args.get("tickers", "").strip()

    if custom_tickers:
        tickers = [t.strip().upper() for t in custom_tickers.split(",") if t.strip()]
    elif market == "all":
        tickers = list(dict.fromkeys(UNIVERSES["nse"] + UNIVERSES["bse"] + UNIVERSES["nasdaq"]))
    else:
        tickers = UNIVERSES.get(market, UNIVERSES["quick"])

    reports = []
    def _fetch_one(sym: str):
        try:
            rep = data_provider.fetch_stock_data(sym)
            return rep.to_dict() if rep else None
        except Exception:
            return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        for res in executor.map(_fetch_one, tickers):
            if res:
                reports.append(res)

    # Compute KPIs
    bullish = sum(1 for r in reports if r["score"]["total_score"] >= 64)
    neutral = sum(1 for r in reports if 45 <= r["score"]["total_score"] < 64)
    bearish = sum(1 for r in reports if r["score"]["total_score"] < 45)
    stage2 = sum(1 for r in reports if r["technicals"]["minervini_stage_2"])
    elite_f = sum(1 for r in reports if r["fundamentals"]["piotroski_f_score"] >= 8)

    sorted_reports = sorted(reports, key=lambda x: x["score"]["total_score"], reverse=True)
    top_stock = sorted_reports[0] if sorted_reports else None

    return jsonify({
        "status": "success",
        "market": market,
        "count": len(reports),
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "kpis": {
            "top_stock": top_stock,
            "bullish_count": bullish,
            "neutral_count": neutral,
            "bearish_count": bearish,
            "stage2_count": stage2,
            "elite_f_count": elite_f
        },
        "stocks": sorted_reports
    })

@app.route("/api/inspect")
def inspect_stock():
    ticker = request.args.get("ticker", "").strip().upper()
    if not ticker:
        return jsonify({"status": "error", "message": "Ticker symbol is required"}), 400

    report = data_provider.fetch_stock_data(ticker)
    if not report:
        return jsonify({"status": "error", "message": f"Could not retrieve data for {ticker}"}), 404

    return jsonify({
        "status": "success",
        "stock": report.to_dict()
    })

@app.route("/api/ipos")
def get_ipos():
    market = request.args.get("market", "all")
    status = request.args.get("status", "all")
    ipos = ipo_engine.get_all_ipos(market=market, status=status)
    return jsonify({
        "status": "success",
        "count": len(ipos),
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "ipos": [i.to_dict() for i in ipos]
    })

@app.route("/api/clear_cache", methods=["POST"])
def clear_cache():
    cache.clear()
    return jsonify({"status": "success", "message": "Cache cleared successfully."})

def run_app(port: int = 5050, open_browser: bool = True):
    is_cloud = any(os.environ.get(k) for k in ("RENDER", "RAILWAY_ENVIRONMENT", "K_SERVICE", "FLY_APP_NAME", "DYNO"))
    host = os.environ.get("HOST", "0.0.0.0" if is_cloud else "127.0.0.1")
    url = f"http://{host}:{port}"
    if open_browser and not is_cloud:
        # Give server a moment to start then open in default browser
        import threading
        import time
        def _open():
            time.sleep(1.0)
            webbrowser.open(f"http://127.0.0.1:{port}")
        threading.Thread(target=_open, daemon=True).start()

    print(f"🚀 MarketSentinel Desktop App running at {url}")
    app.run(host=host, port=port, debug=False)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    run_app(port=port)
