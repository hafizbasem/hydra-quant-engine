<div align="center">

# Hydra Quant Engine v2.0

**Zero-dependency Python 3.12+ quantitative grid & algorithmic trading framework featuring 4 grid strategies, 9 pure-Python technical indicators, institutional drawdown circuit breakers, deterministic backtesting, SVG HTML tearsheets, CLI, Docker & live local Strategy Lab.**

[![CI Pytest & Ruff](https://github.com/hafizbasem/hydra-quant-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/hafizbasem/hydra-quant-engine/actions/workflows/ci.yml)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Zero Runtime Deps](https://img.shields.io/badge/Runtime_Deps-0_(Pure_Stdlib)-22C55E?style=for-the-badge)](#architecture)
[![Docker Ready](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](Dockerfile)
[![License: MIT](https://img.shields.io/badge/License-MIT-F97316?style=for-the-badge)](LICENSE)

</div>

---

> **Risk Disclaimer:** Provided strictly for quantitative research, deterministic backtesting, and Binance Testnet experimentation. Never deploy live capital without independent risk auditing.

---

## Core Capabilities

| Module | What It Does |
| :--- | :--- |
| **`hydra_quant.strategies`** | **4 Algorithmic Grid Engines:** `ArithmeticGridStrategy`, `GeometricGridStrategy`, `FibonacciGridStrategy`, and `VolatilityAdaptiveGridStrategy` (ATR-calibrated band width) |
| **`hydra_quant.indicators`** | **Pure-Python Indicator Suite:** `SMA`, `EMA`, `RSI(14)`, `MACD`, `Bollinger Bands`, `ATR`, `VWAP`, and annualized `realized_volatility` |
| **`hydra_quant.risk`** | **Institutional `RiskManager`:** Max Drawdown circuit breaker, portfolio exposure cap, slippage (bps) & maker/taker fee model, plus Half-Kelly position sizing |
| **`hydra_quant.backtest`** | **Deterministic Event-Driven `BacktestEngine`:** CSV OHLCV loader + synthetic regime generator (`mean_reverting`, `trending`, `volatile`) computing **Sharpe, Sortino, Max Drawdown, Win Rate, Profit Factor, and Equity Curve** |
| **`hydra_quant.ai_signals`** | **Market Regime Classifier:** Diagnoses `RANGE_BOUND`, `UPTREND_MOMENTUM`, `OVERSOLD_PULLBACK`, or `HIGH_VOLATILITY` and recommends the optimal grid topology |
| **`hydra_quant.reporting`** | **Standalone SVG HTML Tearsheet & JSON Exporter:** Zero-dependency dark-mode tearsheet with embedded SVG equity curve and trade ledger |
| **`hydra_quant.dashboard`** | **Built-in Strategy Lab Web UI:** Local HTTP server comparing all 4 strategies live on an interactive HTML5 Canvas equity chart |

---

## Quick Start

```bash
git clone https://github.com/hafizbasem/hydra-quant-engine.git
cd hydra-quant-engine
pip install -e ".[dev]"
```

### Run CLI Commands

```bash
# 1. Classify market regime and recommend a strategy
hydra-quant scan --regime volatile --bars 240

# 2. Compare all 4 grid strategies side-by-side
hydra-quant compare --regime mean_reverting --capital 10000

# 3. Run backtest and export interactive HTML tearsheet + JSON metrics
hydra-quant backtest --strategy volatility_adaptive --out ./reports

# 4. Launch the interactive local Strategy Lab dashboard
hydra-quant dashboard --port 8088
```

### Docker

```bash
docker compose up --build
# Visit http://localhost:8088
```

---

## Testing & Linting

```bash
ruff check src tests
pytest -v
```

---

## Contributing & Security

- Never commit `.env`, exchange keys, or live trading logs.
- See [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).
