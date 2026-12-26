<div align="center">

<img src="docs/assets/hero.svg" alt="Hydra Quant Engine v2.5 — Quantitative Grid Backtester, Walk-Forward Optimizer & Monte Carlo Risk Lab" width="100%" />

<br />

[![Live Quant Lab](https://img.shields.io/badge/Live_Quant_Lab-GitHub_Pages-10B981?style=for-the-badge&logo=githubpages&logoColor=white)](https://hafizbasem.github.io/hydra-quant-engine/)
[![CI Pytest & Ruff](https://github.com/hafizbasem/hydra-quant-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/hafizbasem/hydra-quant-engine/actions/workflows/ci.yml)
[![Release v3.0.0](https://img.shields.io/badge/Release-v3.0.0-F97316?style=for-the-badge)](https://github.com/hafizbasem/hydra-quant-engine/releases/latest)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Zero Runtime Deps](https://img.shields.io/badge/Runtime_Deps-0_(Pure_Stdlib)-22C55E?style=for-the-badge)](docs/ARCHITECTURE.md)
[![Docker Ready](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](Dockerfile)
[![License: MIT](https://img.shields.io/badge/License-MIT-38BDF8?style=for-the-badge)](LICENSE)

</div>

---

> **Risk Disclaimer:** Built strictly for quantitative research, deterministic walk-forward backtesting, Monte Carlo tail-risk analysis, and Binance Testnet experimentation. Never deploy live capital without independent risk auditing.

---

## Institutional Quantitative Subsystems (v2.5)

> Full system diagram: [**docs/ARCHITECTURE.md**](docs/ARCHITECTURE.md)

| Subsystem | Module | Capabilities |
| :--- | :--- | :--- |
| **4 Grid Topologies** | [`strategies.py`](src/hydra_quant/strategies.py) | `ArithmeticGrid`, `GeometricGrid`, `FibonacciGrid`, and ATR-calibrated `VolatilityAdaptiveGrid` |
| **Walk-Forward Optimizer** | [`optimizer.py`](src/hydra_quant/optimizer.py) | Out-of-sample 70/30 train/test grid search with drawdown-penalized anti-overfitting ranking |
| **Bootstrap Monte Carlo** | [`montecarlo.py`](src/hydra_quant/montecarlo.py) | 500–10,000-path return bootstrap computing `P5 / P50 / P95` equity, **VaR 95%**, **CVaR 95%**, and **Ruin Probability** |
| **Risk-Parity Portfolio** | [`portfolio.py`](src/hydra_quant/portfolio.py) | Multi-asset inverse-volatility weighting, pairwise Pearson correlation matrix, and Diversification Ratio |
| **9 Technical Indicators** | [`indicators.py`](src/hydra_quant/indicators.py) | Pure-Python `SMA`, `EMA`, `RSI`, `MACD`, `Bollinger Bands`, `ATR`, `VWAP`, and annualized `realized_volatility` |
| **Risk Circuit Breakers** | [`risk.py`](src/hydra_quant/risk.py) | Max Drawdown auto-halt, exposure cap, slippage (bps), fee model, and Half-Kelly position sizing |
| **SVG Tearsheet & Web Lab** | [`reporting.py`](src/hydra_quant/reporting.py) & [`dashboard.py`](src/hydra_quant/dashboard.py) | Standalone dark-mode HTML tearsheets with embedded SVG equity curves + interactive Canvas Strategy Lab |

---

## CLI Command Reference

```bash
pip install -e ".[dev]"

# 1. Classify market regime & recommend optimal grid topology
hydra-quant scan --regime volatile --bars 240

# 2. Walk-forward parameter optimization (out-of-sample validated)
hydra-quant optimize --regime mean_reverting --top 5

# 3. Bootstrap Monte Carlo VaR 95% / CVaR 95% risk simulation
hydra-quant montecarlo --strategy geometric --paths 500

# 4. Multi-asset inverse-volatility risk-parity weights & correlations
hydra-quant portfolio --bars 240

# 5. Run backtest + export standalone SVG HTML tearsheet & JSON metrics
hydra-quant backtest --strategy volatility_adaptive --out ./reports

# 6. Launch interactive Strategy Lab web dashboard
hydra-quant dashboard --port 8088
```

### Docker

```bash
docker compose up --build
```

---

## Verification

```bash
ruff check src tests
pytest -v
```

## License

Released under the [MIT License](LICENSE).
