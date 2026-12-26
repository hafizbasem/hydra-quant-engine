"""Bootstrap Monte Carlo Risk & Tail-Event Simulator (VaR, CVaR, Ruin Probability)."""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class MonteCarloSummary:
    paths: int
    horizon_bars: int
    initial_capital: float
    p05_equity: float
    p50_equity: float
    p95_equity: float
    var_95_pct: float
    cvar_95_pct: float
    ruin_probability_pct: float
    expected_return_pct: float


def run_monte_carlo(
    equity_curve: Sequence[float],
    paths: int = 500,
    horizon_bars: int = 240,
    ruin_drawdown_pct: float = 0.25,
    seed: int = 42,
) -> MonteCarloSummary:
    """Bootstraps historical bar returns to estimate terminal equity quantiles & tail risk."""
    if len(equity_curve) < 10:
        raise ValueError("Need at least 10 equity curve observations")
    rets = [
        (equity_curve[i] - equity_curve[i - 1]) / equity_curve[i - 1]
        for i in range(1, len(equity_curve))
        if equity_curve[i - 1] > 0
    ]
    if not rets:
        raise ValueError("Unable to compute returns from equity curve")

    init_cap = float(equity_curve[0])
    rng = random.Random(seed)
    terminals: list[float] = []
    ruined = 0

    for _ in range(paths):
        eq = init_cap
        peak = init_cap
        hit_ruin = False
        for _ in range(horizon_bars):
            r = rets[rng.randrange(len(rets))]
            eq = max(0.0, eq * (1.0 + r))
            peak = max(peak, eq)
            if peak > 0 and (peak - eq) / peak >= ruin_drawdown_pct:
                hit_ruin = True
        if hit_ruin:
            ruined += 1
        terminals.append(eq)

    terminals.sort()
    n = len(terminals)
    p05 = terminals[max(0, int(0.05 * (n - 1)))]
    p50 = terminals[int(0.50 * (n - 1))]
    p95 = terminals[min(n - 1, int(0.95 * (n - 1)))]

    tail_cut = max(1, math.ceil(0.05 * n))
    tail_losses = [max(0.0, (init_cap - eq) / init_cap) for eq in terminals[:tail_cut]]
    var_95 = max(0.0, (init_cap - p05) / init_cap) * 100.0
    cvar_95 = (sum(tail_losses) / len(tail_losses)) * 100.0
    mean_term = sum(terminals) / n

    return MonteCarloSummary(
        paths=paths,
        horizon_bars=horizon_bars,
        initial_capital=round(init_cap, 2),
        p05_equity=round(p05, 2),
        p50_equity=round(p50, 2),
        p95_equity=round(p95, 2),
        var_95_pct=round(var_95, 2),
        cvar_95_pct=round(cvar_95, 2),
        ruin_probability_pct=round((ruined / paths) * 100.0, 2),
        expected_return_pct=round(((mean_term - init_cap) / init_cap) * 100.0, 2),
    )
