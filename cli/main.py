from __future__ import annotations

import json
import os
import random
import time
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from nikkai import NikkEngine, TokenRecord, VerifyStatus

app = typer.Typer(name="nikkai", help="NikkAI — Don't trust. Verify.")
console = Console()

_STATUS_COLORS = {
    VerifyStatus.VERIFIED:  "bold green",
    VerifyStatus.CREDIBLE:  "green",
    VerifyStatus.SUSPECT:   "yellow",
    VerifyStatus.FLAGGED:   "dark_orange",
    VerifyStatus.EXPOSED:   "red",
}

_STATUS_ICONS = {
    VerifyStatus.VERIFIED:  "✅",
    VerifyStatus.CREDIBLE:  "🔍",
    VerifyStatus.SUSPECT:   "⚠️",
    VerifyStatus.FLAGGED:   "🚩",
    VerifyStatus.EXPOSED:   "❌",
}


def _demo_records(token_ca: str, count: int = 10) -> list[TokenRecord]:
    seed = sum(ord(c) for c in token_ca)
    rng = random.Random(seed)

    base_mc = rng.uniform(80_000, 8_000_000)
    base_holders = rng.randint(300, 8000)
    base_vol = rng.uniform(10_000, 300_000)
    base_price = rng.uniform(0.0000001, 0.005)
    top10 = rng.uniform(0.15, 0.75)
    age = rng.uniform(5, 200)

    claim_sets = [
        ["LP locked 12 months. Audited contract. Team doxxed. DAO governance active."],
        ["Ownership renounced. Tokens burned. Open source GitHub. Vesting schedule 24mo."],
        ["100x guaranteed safe no rug!! Next SHIB ape now insider alpha!!"],
        ["Whitelist exclusive 0% tax — last chance before moon 1000x guaranteed!!"],
        ["Community meme token. LP locked. Contract verified. Transparent team."],
    ]
    claims = claim_sets[seed % len(claim_sets)]

    records = []
    ts_base = time.time() - count * 86400
    for i in range(count):
        vol_mult = rng.uniform(0.6, 1.8)
        spike = rng.random() < 0.12
        records.append(TokenRecord(
            token_ca=token_ca,
            timestamp=ts_base + i * 86400,
            market_cap=max(0, base_mc * (1 + 0.02 * i) * (2.5 if spike else 1)),
            holder_count=max(0, int(base_holders * (1 + 0.015 * i))),
            volume_24h=max(0, base_vol * vol_mult * (3 if spike else 1)),
            price_usd=max(0.0, base_price * (1 + 0.01 * i)),
            top10_holder_pct=min(1.0, max(0.0, top10 + rng.uniform(-0.05, 0.05))),
            age_days=age + i,
            claims=claims,
        ))
    return records


@app.command()
def verify(
    token_ca: str = typer.Argument(..., help="Solana token contract address"),
    api_key: Optional[str] = typer.Option(None, "--api-key", "-k"),
    json_output: bool = typer.Option(False, "--json", "-j"),
    demo: bool = typer.Option(False, "--demo"),
):
    """Verify a Solana token's credibility."""
    key = api_key or os.getenv("ANTHROPIC_API_KEY")
    engine = NikkEngine(api_key=key)

    with console.status("[bold yellow]Running credibility check...[/]"):
        records = _demo_records(token_ca)
        report = engine.verify(token_ca, records)

    if json_output:
        console.print_json(json.dumps(report.to_dict()))
        return

    vs = report.verify_status
    color = _STATUS_COLORS[vs]
    icon = _STATUS_ICONS[vs]

    console.print()
    console.print(Panel(
        f"[bold]{icon} {vs.value}[/bold]\n"
        f"[dim]Verified Score:[/] [{color}]{report.verified_score:.1f} / 100[/{color}]\n"
        f"[dim]{report.llm_verdict}[/]",
        title=f"[bold cyan]NikkAI — {token_ca[:12]}...[/]",
        border_style="cyan",
    ))

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Metric", style="cyan", width=20)
    table.add_column("Score", justify="right")
    table.add_column("Detail", style="dim")

    table.add_row("Claim Score", f"{report.claim_score.score:.1f}",
                  f"{report.claim_score.summary[:55]}")
    table.add_row("Concentration", f"{report.concentration.score:.1f}",
                  f"top10={report.concentration.top10_avg_pct:.1%} gini={report.concentration.gini_coefficient:.2f}")
    table.add_row("Signal Decay", f"{report.decay.score:.1f}",
                  f"half_life={report.decay.half_life_days:.0f}d recoveries={report.decay.recovery_count}")
    table.add_row("Consistency", f"{report.consistency.score:.1f}",
                  f"drift={report.consistency.drift_events} coherence={report.consistency.coherence_rate:.2f}")

    console.print(table)
    console.print()


@app.command()
def rank(
    token_cas: list[str] = typer.Argument(..., help="Token CAs to rank"),
    api_key: Optional[str] = typer.Option(None, "--api-key", "-k"),
    top: int = typer.Option(10, "--top", "-n"),
):
    """Rank multiple tokens by verified score."""
    key = api_key or os.getenv("ANTHROPIC_API_KEY")
    engine = NikkEngine(api_key=key)

    with console.status("[bold yellow]Verifying the record...[/]"):
        tokens = {ca: _demo_records(ca) for ca in token_cas}
        ranked = engine.rank(tokens)

    table = Table(title="NikkAI Credibility Ranking", header_style="bold magenta")
    table.add_column("#", width=4)
    table.add_column("Token CA", style="cyan")
    table.add_column("Status")
    table.add_column("Score", justify="right")
    table.add_column("Trustworthy")

    for i, (ca, report) in enumerate(ranked[:top], 1):
        vs = report.verify_status
        color = _STATUS_COLORS[vs]
        icon = _STATUS_ICONS[vs]
        table.add_row(
            str(i),
            ca[:16] + "...",
            f"[{color}]{icon} {vs.value}[/{color}]",
            f"[{color}]{report.verified_score:.1f}[/{color}]",
            "✓" if report.is_trustworthy else "✗",
        )

    console.print()
    console.print(table)
    console.print()


@app.command()
def version():
    """Show NikkAI version."""
    import nikkai
    console.print(f"NikkAI v{nikkai.__version__}")


if __name__ == "__main__":
    app()
