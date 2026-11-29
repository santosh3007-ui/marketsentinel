"""
Rich Interactive CLI Interface for MarketSentinel
Displays color-coded tables, KPI cards, verdicts, and institutional strategies in terminal.
"""
from typing import List, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.columns import Columns
from rich import box
from analytics.models import StockReport, IPORecord

console = Console()

def print_banner():
    banner_text = """
    ███████╗███╗   ██╗████████╗███████╗██████╗ ██████╗ ██████╗ ██╗███████╗███████╗
    ██╔════╝████╗  ██║╚══██╔══╝██╔════╝██╔══██╗██╔══██╗██╔══██╗██║██╔════╝██╔════╝
    █████╗  ██╔██╗ ██║   ██║   █████╗  ██████╔╝██████╔╝██████╔╝██║███████╗█████╗  
    ██╔══╝  ██║╚██╗██║   ██║   ██╔══╝  ██╔═══╝ ██╔══██╗██╔══██╗██║╚════██║██╔══╝  
    ███████╗██║ ╚████║   ██║   ███████╗██║     ██║  ██║██║  ██║██║███████║███████╗
    ╚══════╝╚═╝  ╚═══╝   ╚═╝   ╚══════╝╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝╚══════╝╚══════╝
    [bold cyan]MarketSentinel v2.0[/bold cyan] | Institutional Multi-Factor Quant Screener (BSE • NSE • NASDAQ)
    """
    console.print(Panel(banner_text, border_style="cyan", expand=False))

def print_kpi_summary(reports: List[StockReport]):
    if not reports:
        return

    sorted_reports = sorted(reports, key=lambda x: x.score.total_score, reverse=True)
    top_stock = sorted_reports[0]
    bullish_count = sum(1 for r in reports if r.score.total_score >= 64)
    bearish_count = sum(1 for r in reports if r.score.total_score < 45)
    neutral_count = len(reports) - bullish_count - bearish_count

    vcp_setups = [r.ticker for r in reports if r.technicals.vcp_setup or r.technicals.minervini_stage_2]
    vcp_str = ", ".join(vcp_setups[:4]) if vcp_setups else "None in scan"

    highest_piotroski = max(reports, key=lambda x: x.fundamentals.piotroski_f_score)

    p1 = Panel(
        f"[bold green]{top_stock.ticker}[/bold green] ({top_stock.market})\n"
        f"Score: [bold yellow]{top_stock.score.total_score}/100[/bold yellow]\n"
        f"Price: {top_stock.technicals.currency}{top_stock.technicals.current_price}\n"
        f"Verdict: {top_stock.score.badge}",
        title="🌟 TOP QUANT PICK",
        border_style="green"
    )

    p2 = Panel(
        f"[green]Bullish / Strong Buy:[/green] {bullish_count}\n"
        f"[yellow]Hold / Neutral:[/yellow] {neutral_count}\n"
        f"[red]Weak / Avoid:[/red] {bearish_count}\n"
        f"Total Analyzed: {len(reports)}",
        title="📈 MARKET BREADTH",
        border_style="cyan"
    )

    p3 = Panel(
        f"Ticker: [bold cyan]{highest_piotroski.ticker}[/bold cyan]\n"
        f"F-Score: [bold green]{highest_piotroski.fundamentals.piotroski_f_score}/9[/bold green]\n"
        f"ROCE: {highest_piotroski.fundamentals.roce_pct}%\n"
        f"Debt/Equity: {highest_piotroski.fundamentals.debt_to_equity}",
        title="💎 ELITE CAPITAL EFFICIENCY",
        border_style="magenta"
    )

    p4 = Panel(
        f"[bold]{vcp_str}[/bold]\n"
        f"Contraction: 5-Day tight volatility\n"
        f"Stage: Institutional Accumulation",
        title="🚀 MINERVINI VCP / STAGE 2",
        border_style="yellow"
    )

    console.print(Columns([p1, p2, p3, p4]))
    console.print()

def print_stock_table(reports: List[StockReport]):
    table = Table(
        title="📊 INSTITUTIONAL QUANT SCREENS (NSE • BSE • NASDAQ)",
        box=box.ROUNDED,
        header_style="bold cyan",
        show_lines=True
    )

    table.add_column("#", justify="center", style="dim", width=4)
    table.add_column("Ticker", style="bold white", width=12)
    table.add_column("Market", justify="center", width=8)
    table.add_column("Price", justify="right", width=11)
    table.add_column("Day %", justify="right", width=7)
    table.add_column("RS (0-99)", justify="center", width=8)
    table.add_column("Minervini / VCP", justify="center", width=16)
    table.add_column("CAN SLIM", justify="center", width=9)
    table.add_column("Piotroski", justify="center", width=9)
    table.add_column("ROCE %", justify="right", width=8)
    table.add_column("D/E", justify="right", width=6)
    table.add_column("Score", justify="center", style="bold", width=7)
    table.add_column("Verdict", justify="center", width=15)

    sorted_reports = sorted(reports, key=lambda x: x.score.total_score, reverse=True)

    for i, r in enumerate(sorted_reports, start=1):
        sc = r.score.total_score
        if sc >= 78:
            score_str = f"[bold green]{sc}[/bold green]"
            verdict_str = f"[bold green]{r.score.badge}[/bold green]"
        elif sc >= 64:
            score_str = f"[cyan]{sc}[/cyan]"
            verdict_str = f"[cyan]{r.score.badge}[/cyan]"
        elif sc >= 45:
            score_str = f"[yellow]{sc}[/yellow]"
            verdict_str = f"[yellow]{r.score.badge}[/yellow]"
        elif sc >= 30:
            score_str = f"[magenta]{sc}[/magenta]"
            verdict_str = f"[magenta]{r.score.badge}[/magenta]"
        else:
            score_str = f"[bold red]{sc}[/bold red]"
            verdict_str = f"[bold red]{r.score.badge}[/bold red]"

        chg = r.technicals.change_pct
        chg_str = f"[green]+{chg}%[/green]" if chg > 0 else (f"[red]{chg}%[/red]" if chg < 0 else f"{chg}%")

        # Trend & VCP
        if r.technicals.minervini_stage_2 and r.technicals.vcp_setup:
            trend_str = "[bold magenta]Stage 2 + VCP 🚀[/bold magenta]"
        elif r.technicals.minervini_stage_2:
            trend_str = "[bold green]Stage 2 ↗[/bold green]"
        elif r.technicals.vcp_setup:
            trend_str = "[magenta]VCP Setup[/magenta]"
        elif "UPTREND" in r.technicals.trend_verdict:
            trend_str = "[green]Uptrend ↗[/green]"
        else:
            trend_str = "[dim]Consolidating[/dim]"

        # RS Rating
        rs = r.technicals.rs_rating
        rs_str = f"[bold green]{rs}[/bold green]" if rs >= 80 else (f"[cyan]{rs}[/cyan]" if rs >= 65 else f"{rs}")

        # CAN SLIM
        cs = r.fundamentals.can_slim_score
        cs_str = f"[bold green]{cs}/7[/bold green]" if cs >= 5 else (f"[yellow]{cs}/7[/yellow]" if cs >= 3 else f"{cs}/7")

        # Piotroski
        f_score = r.fundamentals.piotroski_f_score
        f_str = f"[bold green]{f_score}/9[/bold green]" if f_score >= 7 else (f"[yellow]{f_score}/9[/yellow]" if f_score >= 4 else f"[red]{f_score}/9[/red]")

        # ROCE
        roce = f"{r.fundamentals.roce_pct}%" if r.fundamentals.roce_pct is not None else "-"

        # Debt/Equity
        de = str(r.fundamentals.debt_to_equity) if r.fundamentals.debt_to_equity is not None else "-"

        table.add_row(
            str(i),
            r.ticker,
            r.market,
            f"{r.technicals.currency}{r.technicals.current_price:,.2f}",
            chg_str,
            rs_str,
            trend_str,
            cs_str,
            f_str,
            roce,
            de,
            score_str,
            verdict_str
        )

    console.print(table)
    console.print()

def print_stock_deep_dive(report: StockReport):
    console.print(f"\n[bold cyan]═══ INSTITUTIONAL QUANT ANALYSIS: {report.name} ({report.ticker}) ═══[/bold cyan]")

    strats = " • ".join([s.replace('_', ' ') for s in report.score.strategies_matched]) if report.score.strategies_matched else "Standard Universe"
    console.print(f"[bold yellow]Matched Strategies:[/bold yellow] [bold green]{strats}[/bold green]\n")

    t_text = (
        f"• Price: [bold]{report.technicals.currency}{report.technicals.current_price}[/bold] (Day: {report.technicals.change_pct}%)\n"
        f"• Minervini Stage 2: {'[bold green]YES[/bold green]' if report.technicals.minervini_stage_2 else '[yellow]NO[/yellow]'}\n"
        f"• Volatility Contraction Pattern (VCP): {'[bold magenta]YES (Tight 5-day contraction)[/bold magenta]' if report.technicals.vcp_setup else 'NO'}\n"
        f"• Relative Strength Rating: [bold cyan]{report.technicals.rs_rating}/99[/bold cyan]\n"
        f"• Golden Cross (50/200 EMA): {'[green]YES[/green]' if report.technicals.golden_cross else '[red]NO[/red]'}\n"
        f"• RSI (14): {report.technicals.rsi_14} ({report.technicals.rsi_signal})\n"
        f"• MACD Signal: {report.technicals.macd_signal_label}\n"
        f"• Relative Volume (RVOL): {report.technicals.rvol}x 20-Day Avg\n"
        f"• 52-Week Range: High: {report.technicals.high_52w} (-{report.technicals.dist_52w_high_pct}%) | Low: {report.technicals.low_52w}"
    )

    f_text = (
        f"• William O'Neil CAN SLIM Score: [bold yellow]{report.fundamentals.can_slim_score} / 7 Criteria Met[/bold yellow]\n"
        f"• Piotroski F-Score: [bold green]{report.fundamentals.piotroski_f_score}/9[/bold green] (Balance Sheet Quality)\n"
        f"• ROCE: {report.fundamentals.roce_pct}% | Return on Equity (ROE): {report.fundamentals.roe_pct}%\n"
        f"• Debt-to-Equity: {report.fundamentals.debt_to_equity} | Current Ratio: {report.fundamentals.current_ratio}\n"
        f"• EV / EBITDA: {report.fundamentals.ev_to_ebitda} | Free Cash Flow Yield: {report.fundamentals.fcf_yield_pct}%\n"
        f"• Peter Lynch PEG: {report.fundamentals.peg_ratio} | P/E: {report.fundamentals.pe_ratio}\n"
        f"• Graham Number: {report.fundamentals.graham_number} (Margin of Safety: {report.fundamentals.graham_discount_pct}%)\n"
        f"• Institutional Ownership: {report.fundamentals.institutional_holding_pct}%\n"
        f"• Altman Z Safety Zone: {report.fundamentals.altman_z_zone}"
    )

    console.print(Panel(t_text, title="📐 Technicals, Momentum & Minervini VCP", border_style="cyan"))
    console.print(Panel(f_text, title="🏛 Fundamentals, CAN SLIM & Capital Quality", border_style="green"))

    bullish_list = "\n".join([f"  [green]✔[/green] {r}" for r in report.score.reasons_bullish]) or "  None identified"
    bearish_list = "\n".join([f"  [red]✖[/red] {r}" for r in report.score.reasons_bearish]) or "  None identified"

    score_text = (
        f"[bold]Rating Breakdown:[/bold] "
        f"Technicals: [cyan]{report.score.technical_score}/35[/cyan] | "
        f"Fundamentals: [green]{report.score.fundamental_score}/35[/green] | "
        f"Valuation: [yellow]{report.score.valuation_score}/20[/yellow] | "
        f"Momentum: [magenta]{report.score.momentum_score}/10[/magenta]\n"
        f"[bold]TOTAL SCORE: {report.score.total_score} / 100[/bold] -> {report.score.badge}\n\n"
        f"[bold green]Bullish Institutional Catalysts:[/bold green]\n{bullish_list}\n\n"
        f"[bold red]Cautions & Risk Factors:[/bold red]\n{bearish_list}"
    )
    console.print(Panel(score_text, title="🎯 Quantitative Rating & Verdict", border_style="yellow"))
    console.print()

def print_ipo_table(ipos: List[IPORecord]):
    table = Table(
        title="🔔 IPO INTELLIGENCE & TRACKER (NSE • BSE • NASDAQ • NYSE)",
        box=box.ROUNDED,
        header_style="bold magenta",
        show_lines=True
    )

    table.add_column("Company Name", style="bold white", width=26)
    table.add_column("Symbol", justify="center", width=12)
    table.add_column("Market", justify="center", width=10)
    table.add_column("Status", justify="center", width=15)
    table.add_column("Dates (Open - Close)", justify="center", width=22)
    table.add_column("Issue Size", justify="right", width=14)
    table.add_column("Price Band", justify="right", width=16)
    table.add_column("GMP / Listing Gain", justify="right", width=18)
    table.add_column("Sentiment", justify="center", width=16)

    for ipo in ipos:
        if ipo.status == "ACTIVE":
            status_str = "[bold green]🟢 OPEN / ACTIVE[/bold green]"
        elif ipo.status == "UPCOMING":
            status_str = "[yellow]⏳ UPCOMING[/yellow]"
        else:
            status_str = "[cyan]✔ RECENTLY LISTED[/cyan]"

        dates_str = f"{ipo.open_date} to {ipo.close_date}" if ipo.close_date else ipo.open_date

        if ipo.listing_gain_pct is not None:
            gmp_str = f"[green]+{ipo.listing_gain_pct}% Listing[/green]" if ipo.listing_gain_pct > 0 else f"[red]{ipo.listing_gain_pct}% Listing[/red]"
        elif ipo.gmp_premium_pct is not None:
            gmp_str = f"[green]+{ipo.gmp_premium_pct}% GMP[/green]" if ipo.gmp_premium_pct > 0 else f"[red]{ipo.gmp_premium_pct}% GMP[/red]"
        else:
            gmp_str = "TBD"

        if "VERY BULLISH" in ipo.overall_sentiment:
            sentiment_str = "[bold green]🚀 VERY BULLISH[/bold green]"
        elif "BULLISH" in ipo.overall_sentiment:
            sentiment_str = "[green]🟢 BULLISH[/green]"
        elif "CAUTION" in ipo.overall_sentiment:
            sentiment_str = "[red]🔴 CAUTION[/red]"
        else:
            sentiment_str = "[yellow]🟡 NEUTRAL[/yellow]"

        table.add_row(
            ipo.company_name,
            ipo.symbol,
            ipo.market,
            status_str,
            dates_str,
            ipo.issue_size,
            ipo.price_band,
            gmp_str,
            sentiment_str
        )

    console.print(table)
    console.print()
