# Architecture — Hydra Quant Engine v2.5

## Quantitative Pipeline

```mermaid
flowchart LR
    DATA["OHLCV CSV / Synthetic<br/>Regime Generator"] --> IND["Indicators Engine<br/>(SMA/EMA/RSI/MACD/BB/ATR/VWAP)"]
    IND --> REG["Market Regime Classifier<br/>(ai_signals.py)"]
    REG --> STRAT["4 Grid Topologies<br/>(Arithmetic / Geometric / Fib / ATR)"]
    STRAT --> BT["Deterministic BacktestEngine<br/>+ RiskManager Circuit Breaker"]
    BT --> OPT["Walk-Forward Optimizer<br/>(Train/Test Split)"]
    BT --> MC["Bootstrap Monte Carlo<br/>(VaR 95% · CVaR 95% · Ruin %)"]
    BT --> PORT["Risk-Parity Allocator<br/>(Correlation Matrix)"]
    BT --> REP["SVG HTML Tearsheet &<br/>Local Strategy Lab Dashboard"]
```

## Zero-Dependency Design

The entire quantitative core (`src/hydra_quant/`) runs strictly on Python 3.12+ standard library math/statistics/http modules — guaranteeing deterministic reproducibility, sub-second CI execution, and zero C-compiler or binary-wheel friction across Windows, Linux, and Docker containers.
