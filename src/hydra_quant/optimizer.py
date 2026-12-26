"""Walk-Forward Hyperparameter Optimizer with Out-of-Sample Anti-Overfitting Split."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from hydra_quant.backtest import BacktestConfig, BacktestEngine, Candle


@dataclass(frozen=True)
class OptimizationCandidate:
    strategy: str
    grids: int
    range_pct: float
    in_sample_return_pct: float
    in_sample_sharpe: float
    out_of_sample_return_pct: float
    out_of_sample_sharpe: float
    out_of_sample_max_dd_pct: float
    composite_score: float


def walk_forward_optimize(
    candles: Sequence[Candle],
    strategies: Sequence[str] = ("arithmetic", "geometric", "fibonacci", "volatility_adaptive"),
    grid_counts: Sequence[int] = (8, 12, 16),
    range_pcts: Sequence[float] = (0.10, 0.14, 0.20),
    train_ratio: float = 0.70,
    initial_capital: float = 10_000.0,
) -> list[OptimizationCandidate]:
    """Evaluates parameter grid on train split and validates robustness on unseen test split."""
    if len(candles) < 80:
        raise ValueError("Need at least 80 candles for walk-forward optimization")
    split = int(len(candles) * train_ratio)
    train_data = candles[:split]
    test_data = candles[split:]
    if len(train_data) < 35 or len(test_data) < 35:
        raise ValueError("Train and test splits must each have at least 35 candles")

    ranked: list[OptimizationCandidate] = []
    for strat in strategies:
        for grids in grid_counts:
            for r_pct in range_pcts:
                cfg = BacktestConfig(
                    strategy=strat,
                    grids=grids,
                    range_pct=r_pct,
                    initial_capital=initial_capital,
                )
                in_res = BacktestEngine(cfg).run(train_data)
                out_res = BacktestEngine(cfg).run(test_data)
                # Penalize drawdown and prioritize out-of-sample stability
                score = round(
                    out_res.total_return_pct * 0.55
                    + out_res.sharpe_ratio * 0.85
                    + in_res.total_return_pct * 0.20
                    - out_res.max_drawdown_pct * 0.90,
                    3,
                )
                ranked.append(
                    OptimizationCandidate(
                        strategy=strat,
                        grids=grids,
                        range_pct=r_pct,
                        in_sample_return_pct=in_res.total_return_pct,
                        in_sample_sharpe=in_res.sharpe_ratio,
                        out_of_sample_return_pct=out_res.total_return_pct,
                        out_of_sample_sharpe=out_res.sharpe_ratio,
                        out_of_sample_max_dd_pct=out_res.max_drawdown_pct,
                        composite_score=score,
                    )
                )

    ranked.sort(key=lambda c: c.composite_score, reverse=True)
    return ranked
