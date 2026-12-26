# Changelog

## v3.0.0 — Crisis Stress-Testing Engine, Stdlib Binance Connector & Live Quant Lab
- **Historical Crisis Stress Suite (`src/hydra_quant/stress.py`):** Evaluates any grid strategy against Flash Crash (-28%), Bear Winter, 3x ATR Volatility Shock, and Choppy Sideways regimes with circuit-breaker survival scoring.
- **Zero-Dependency Binance Spot & Testnet REST Connector (`src/hydra_quant/exchange.py`):** Stdlib `urllib` + HMAC-SHA256 signing supporting public klines fetching and safe dry-run Testnet order previews.
- **Live Browser Quant Lab (`docs/index.html`):** Interactive GitHub Pages simulator running 4-strategy equity curves and 400-path Bootstrap Monte Carlo VaR 95% right in the browser.
- **Automated Python Wheel + sdist Release Workflow (`release.yml`):** Publishes `.whl`, `.tar.gz`, and `SHA256SUMS.txt` on every `v*` tag.

## v2.5.0 — Monte Carlo VaR, Walk-Forward Optimizer & Risk-Parity Portfolio
- Added `montecarlo.py`, `optimizer.py`, `portfolio.py`, `docs/ARCHITECTURE.md`, and SVG Hero Banner.

## v2.0.0 — Pure Python 3.12+ Quantitative Package Rebuild
- Rebuilt with zero runtime dependencies, 4 grid strategies, 9 technical indicators, circuit-breaker `RiskManager`, HTML SVG tearsheets, Strategy Lab dashboard, CLI, and Docker.
