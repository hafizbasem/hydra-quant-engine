"""Historical Crisis Stress-Testing Engine (Flash Crash, Bear Winter, Vol Shock, Sideways Chop)."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from hydra_quant.backtest import BacktestConfig, BacktestEngine, Candle


@dataclass(frozen=True)
class StressTestResult:
    scenario: str
    strategy: str
    total_return_pct: float
    max_drawdown_pct: float
    sharpe_ratio: float
    total_trades: int
    circuit_breaker_triggered: bool
    survived: bool


def generate_crisis_candles(scenario: str, bars: int = 240, seed: int = 101) -> list[Candle]:
    """Synthesizes deterministic extreme market stress trajectories."""
    rng = random.Random(seed)
    price = 65_000.0
    ts0 = 1_735_689_600
    candles: list[Candle] = []

    for i in range(bars):
        if scenario == "flash_crash":
            # Sharp -28% cascade around bar 90 followed by partial rebound
            if 85 <= i < 100:
                ret = -0.024 + rng.gauss(0.0, 0.012)
            elif 100 <= i < 120:
                ret = 0.010 + rng.gauss(0.0, 0.015)
            else:
                ret = rng.gauss(0.0002, 0.010)
        elif scenario == "bear_winter":
            ret = -0.0032 + rng.gauss(0.0, 0.016)
        elif scenario == "volatility_shock":
            ret = 0.018 * math.sin(i / 3.2) + rng.gauss(0.0, 0.032)
        else:
            # choppy_sideways
            ret = 0.012 * math.sin(i / 5.0) + rng.gauss(0.0, 0.014)

        open_p = price
        close_p = max(50.0, open_p * math.exp(ret))
        wick = abs(rng.gauss(0.0, 0.012))
        high_p = max(open_p, close_p) * (1.0 + wick)
        low_p = max(10.0, min(open_p, close_p) * (1.0 - wick))
        candles.append(
            Candle(
                timestamp=ts0 + i * 3600,
                open=round(open_p, 4),
                high=round(high_p, 4),
                low=round(low_p, 4),
                close=round(close_p, 4),
                volume=round(rng.uniform(150.0, 1200.0), 2),
            )
        )
        price = close_p
    return candles


def run_stress_suite(strategy: str = "volatility_adaptive", bars: int = 240) -> list[StressTestResult]:
    scenarios = ("flash_crash", "bear_winter", "volatility_shock", "choppy_sideways")
    results: list[StressTestResult] = []
    for sc in scenarios:
        candles = generate_crisis_candles(sc, bars=bars)
        res = BacktestEngine(BacktestConfig(strategy=strategy)).run(candles)
        results.append(
            StressTestResult(
                scenario=sc,
                strategy=strategy,
                total_return_pct=res.total_return_pct,
                max_drawdown_pct=res.max_drawdown_pct,
                sharpe_ratio=res.sharpe_ratio,
                total_trades=res.total_trades,
                circuit_breaker_triggered=res.halted,
                survived=res.final_equity >= res.initial_capital * 0.75,
            )
        )
    return results
