"""Multi-Asset Risk-Parity Portfolio Allocation & Pearson Correlation Matrix."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from hydra_quant.indicators import realized_volatility


@dataclass(frozen=True)
class PortfolioAllocation:
    weights: dict[str, float]
    annualized_vols_pct: dict[str, float]
    correlation_matrix: dict[str, dict[str, float]]
    diversification_ratio: float


def _log_returns(prices: Sequence[float]) -> list[float]:
    return [
        math.log(prices[i] / prices[i - 1])
        for i in range(1, len(prices))
        if prices[i - 1] > 0 and prices[i] > 0
    ]


def _pearson(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = min(len(xs), len(ys))
    if n < 3:
        return 0.0
    mx = sum(xs[:n]) / n
    my = sum(ys[:n]) / n
    num = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    dx = math.sqrt(sum((xs[i] - mx) ** 2 for i in range(n)))
    dy = math.sqrt(sum((ys[i] - my) ** 2 for i in range(n)))
    if dx == 0 or dy == 0:
        return 0.0
    return max(-1.0, min(1.0, num / (dx * dy)))


def compute_risk_parity_portfolio(
    asset_closes: Mapping[str, Sequence[float]],
) -> PortfolioAllocation:
    """Computes inverse-volatility risk-parity weights and pairwise correlation matrix."""
    if not asset_closes:
        raise ValueError("asset_closes cannot be empty")

    vols: dict[str, float] = {}
    rets_map: dict[str, list[float]] = {}
    for sym, series in asset_closes.items():
        v = max(realized_volatility(series), 1e-4)
        vols[sym] = v
        rets_map[sym] = _log_returns(series)

    inv_sum = sum(1.0 / v for v in vols.values())
    weights = {sym: round((1.0 / v) / inv_sum, 4) for sym, v in vols.items()}
    # Normalize slight rounding drift on first key
    keys = list(weights.keys())
    drift = round(1.0 - sum(weights.values()), 4)
    weights[keys[0]] = round(weights[keys[0]] + drift, 4)

    corr: dict[str, dict[str, float]] = {}
    for a in keys:
        corr[a] = {}
        for b in keys:
            corr[a][b] = 1.0 if a == b else round(_pearson(rets_map[a], rets_map[b]), 3)

    weighted_vol_sum = sum(weights[k] * vols[k] for k in keys)
    port_var = 0.0
    for a in keys:
        for b in keys:
            port_var += weights[a] * weights[b] * vols[a] * vols[b] * corr[a][b]
    port_vol = math.sqrt(max(port_var, 1e-12))
    div_ratio = round(weighted_vol_sum / port_vol, 3)

    return PortfolioAllocation(
        weights=weights,
        annualized_vols_pct={k: round(v * 100.0, 2) for k, v in vols.items()},
        correlation_matrix=corr,
        diversification_ratio=div_ratio,
    )
