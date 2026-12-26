<div align="center">

# Project Hydra — AI-Assisted Crypto Grid Trading Engine

**Modular Python algorithmic market-analysis and grid trading framework integrating Binance API (Testnet-first), CoinMarketCap telemetry, and AI market-sentiment pipelines.**

[![CI Syntax & Security](https://github.com/hafizbasem/project-hydra-trading-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/hafizbasem/project-hydra-trading-bot/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Binance Testnet Ready](https://img.shields.io/badge/Mode-Testnet_First-F0B90B?style=for-the-badge&logo=binance&logoColor=black)](#quick-start)
[![License: MIT](https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge)](LICENSE)

</div>

---

> **Financial & Risk Disclaimer:** This repository is provided strictly for **educational, research, and Binance Testnet experimentation purposes**. Cryptocurrency trading carries substantial risk of financial loss. Never deploy live capital without independent auditing, risk caps, and thorough paper/testnet validation.

---

## Overview

**Project Hydra** is a modular Python trading and market-analytics toolkit designed around strict separation between exchange connectivity (`core/binance_client.py`), configuration validation (`config.py`), market/reversal scanning (`coinmarketcap_analyzer_fixed.py`), and AI-assisted signal synthesis.

### Key Capabilities

| Module | Purpose |
| :--- | :--- |
| **Grid Strategy Engine (`core/binance_client.py`)** | Automated grid order management with Fibonacci/linear spacing, take-profit, and stop-loss risk rules |
| **Market & Reversal Scanner** | CoinMarketCap volume/momentum/reversal scoring and technical indicator evaluation |
| **AI Market Analysis** | Pluggable LLM market-brief integration via environment-configured API keys (`XAI_API_KEY`, `GEMINI_API_KEY`) |
| **Testnet-First Architecture** | Safe sandbox testing against Binance Testnet before any live deployment |
| **Pydantic Typed Config (`config.py`)** | SecretStr-wrapped credentials loaded strictly from `.env` — zero hardcoded secrets |

---

## Quick Start

```bash
git clone https://github.com/hafizbasem/project-hydra-trading-bot.git
cd project-hydra-trading-bot
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` with your **Binance Testnet** and AI API keys:

```env
BINANCE_API_KEY=your_binance_testnet_api_key
BINANCE_API_SECRET=your_binance_testnet_api_secret
BINANCE_TESTNET=true
XAI_API_KEY=your_xai_api_key
GEMINI_API_KEY=your_gemini_api_key
```

---

## Contributing & Security

- **Never commit `.env`, API keys, or exchange logs.**
- See [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).
