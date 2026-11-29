"""
MarketSentinel Main CLI Application
Enterprise Quantitative Market Screener & IPO Intelligence for BSE, NSE, and NASDAQ.
"""
import sys
import argparse
import json
from pathlib import Path
from typing import List

# Add parent directory to sys.path to allow clean imports
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config.universes import UNIVERSES
from data.provider import data_provider
from data.ipo_engine import ipo_engine
from ui.cli import (
    print_banner,
    print_kpi_summary,
    print_stock_table,
    print_stock_deep_dive,
    print_ipo_table,
    console
)
from ui.html_reporter import generate_html_report
from core.logger import log_info, log_success, log_warning, log_error
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

def parse_args():
    parser = argparse.ArgumentParser(
        description="MarketSentinel - Enterprise Market Quantitative Screener & IPO Intelligence"
    )
    parser.add_argument(
        "--market",
        type=str,
        default="quick",
        choices=["quick", "nse", "bse", "nasdaq", "us_all", "all"],
        help="Market universe to screen (default: quick - top NSE & NASDAQ leaders)"
    )
    parser.add_argument(
        "--tickers",
        type=str,
        default=None,
        help="Custom comma-separated tickers (e.g. 'AAPL,NVDA,TCS.NS,RELIANCE.NS')"
    )
    parser.add_argument(
        "--strategy",
        type=str,
        default="all",
        choices=["all", "vcp", "canslim", "debt_free", "moat", "trending_value", "volume", "distress"],
        help="Filter by institutional strategy (vcp, canslim, debt_free, moat, trending_value, volume, distress)"
    )
    parser.add_argument(
        "--ipo",
        type=str,
        default="all",
        choices=["all", "upcoming", "active", "recent", "none"],
        help="IPO display filter (default: all)"
    )
    parser.add_argument(
        "--inspect",
        type=str,
        default=None,
        help="Deep-dive quantitative inspect on a specific ticker (e.g. 'NVDA' or 'RELIANCE.NS')"
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Bypass local cache and force fresh data fetch"
    )
    parser.add_argument(
        "--export-json",
        type=str,
        default=None,
        help="Filepath to export quantitative results as JSON"
    )
    parser.add_argument(
        "--no-html",
        action="store_true",
        help="Disable HTML report generation"
    )
    return parser.parse_args()

def main():
    args = parse_args()
    print_banner()

    if args.no_cache:
        data_provider.cache_enabled = False
        log_warning("Cache disabled. Fetching fresh market quotes.")

    # 1. Single Ticker Inspection Mode
    if args.inspect:
        ticker = args.inspect.strip().upper()
        console.print(f"\n[cyan]Inspecting single asset:[/cyan] [bold white]{ticker}[/bold white]...")
        report = data_provider.fetch_stock_data(ticker)
        if report:
            print_stock_deep_dive(report)
        else:
            log_error(f"Could not analyze ticker '{ticker}'. Please verify the symbol.")
        return

    # 2. Determine Tickers Universe to Scan
    if args.tickers:
        tickers = [t.strip().upper() for t in args.tickers.split(",") if t.strip()]
    elif args.market == "all":
        # Combine NSE, BSE, NASDAQ
        tickers = list(dict.fromkeys(UNIVERSES["nse"] + UNIVERSES["bse"] + UNIVERSES["nasdaq"]))
    else:
        tickers = UNIVERSES.get(args.market, UNIVERSES["quick"])

    console.print(f"[bold cyan]Scanning Universe:[/bold cyan] {args.market.upper()} ({len(tickers)} assets)\n")

    # 3. Analyze Tickers with Rich Progress Bar
    reports = []
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console
    ) as progress:
        task = progress.add_task("[cyan]Evaluating technicals & fundamentals...", total=len(tickers))
        for t in tickers:
            progress.update(task, description=f"[cyan]Analyzing [bold]{t}[/bold]...")
            rep = data_provider.fetch_stock_data(t)
            if rep:
                reports.append(rep)
            progress.advance(task)

    if not reports:
        log_error("No stocks could be analyzed. Please check network connectivity.")
        return

    # Filter reports by strategy if requested
    if args.strategy != "all":
        strat_key_map = {
            "vcp": "MINERVINI_VCP",
            "canslim": "CAN_SLIM_GROWTH",
            "debt_free": "DEBT_FREE_COMPOUNDER",
            "moat": "BUFFETT_MOAT",
            "trending_value": "TRENDING_VALUE",
            "volume": "VOLUME_BREAKOUT",
            "distress": "HIGH_RISK_DISTRESS"
        }
        target_strat = strat_key_map.get(args.strategy)
        if target_strat:
            filtered_reports = [r for r in reports if target_strat in r.score.strategies_matched]
            if filtered_reports:
                reports = filtered_reports
            else:
                log_warning(f"No stocks matched strategy '{args.strategy}' in current universe. Displaying full scan.")

    # 4. Display KPI Summary & Stock Rankings Table
    print_kpi_summary(reports)
    print_stock_table(reports)

    # 5. Display IPO Tracker (if requested)
    ipos = []
    if args.ipo != "none":
        market_filter = "india" if args.market in ["nse", "bse"] else ("us" if args.market in ["nasdaq", "us_all"] else "all")
        if args.ipo == "upcoming":
            ipos = ipo_engine.get_upcoming_ipos(market=market_filter)
        elif args.ipo == "active":
            ipos = ipo_engine.get_active_ipos(market=market_filter)
        elif args.ipo == "recent":
            ipos = ipo_engine.get_recently_listed_ipos(market=market_filter)
        else:
            ipos = ipo_engine.get_all_ipos(market=market_filter)

        print_ipo_table(ipos)

    # 6. Generate HTML Executive Dashboard
    if not args.no_html:
        html_file = generate_html_report(reports, ipos)
        log_success(f"Interactive Executive HTML Dashboard generated:\n[bold yellow]{html_file}[/bold yellow]")

    # 7. JSON Export (Optional)
    if args.export_json:
        export_data = {
            "stocks": [r.to_dict() for r in reports],
            "ipos": [i.to_dict() for i in ipos]
        }
        Path(args.export_json).write_text(json.dumps(export_data, indent=2), encoding="utf-8")
        log_success(f"Exported JSON data to: {args.export_json}")

if __name__ == "__main__":
    main()
