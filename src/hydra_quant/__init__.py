"""Hydra Quant Engine — Institutional-grade algorithmic grid & backtesting toolkit."""

__version__ = "2.0.0"

from hydra_quant.backtest import BacktestConfig, BacktestEngine, BacktestResult, Candle
from hydra_quant.indicators import (
    atr,
    bollinger_bands,
    ema,
    macd,
    realized_volatility,
    rsi,
    sma,
    vwap,
)
from hydra_quant.risk import RiskLimits, RiskManager
from hydra_quant.strategies import (
    ArithmeticGridStrategy,
    FibonacciGridStrategy,
    GeometricGridStrategy,
    VolatilityAdaptiveGridStrategy,
)

__all__ = [
    "ArithmeticGridStrategy",
    "BacktestConfig",
    "BacktestEngine",
    "BacktestResult",
    "Candle",
    "FibonacciGridStrategy",
    "GeometricGridStrategy",
    "RiskLimits",
    "RiskManager",
    "VolatilityAdaptiveGridStrategy",
    "__version__",
    "atr",
    "bollinger_bands",
    "ema",
    "macd",
    "realized_volatility",
    "rsi",
    "sma",
    "vwap",
]
