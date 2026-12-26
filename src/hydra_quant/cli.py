"""Command-Line Interface for Hydra Quant Engine."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict

from hydra_quant.ai_signals import analyze_market_regime
from hydra_quant.backtest import (
    BacktestConfig,
    BacktestEngine,
    generate_synthetic_candles,
    load_candles_csv,
)
from hydra_quant.dashboard import serve_dashboard
from hydra_quant.reporting import export_tearsheet
from hydra_quant.strategies import STRATEGY_REGISTRY


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="hydra-quant",
        description="Hydra Quant Engine v2.0 — Algorithmic Grid Backtester, Regime Scanner & Dashboard",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_bt = sub.add_parser("backtest", help="Run a deterministic strategy backtest")
    p_bt.add_argument("--symbol", default="BTC/USDT")
    p_bt.add_argument("--strategy", choices=list(STRATEGY_REGISTRY.keys()), default="geometric")
    p_bt.add_argument("--capital", type=float, default=10_000.0)
    p_bt.add_argument("--grids", type=int, default=12)
    p_bt.add_argument("--regime", choices=["mean_reverting", "trending", "volatile"], default="mean_reverting")
    p_bt.add_argument("--bars", type=int, default=360)
    p_bt.add_argument("--csv", default="", help="Optional OHLCV CSV file path")
    p_bt.add_argument("--out", default="", help="Optional directory to export HTML tearsheet & JSON")

    p_cmp = sub.add_parser("compare", help="Compare all 4 grid strategies side-by-side")
    p_cmp.add_argument("--regime", choices=["mean_reverting", "trending", "volatile"], default="mean_reverting")
    p_cmp.add_argument("--bars", type=int, default=360)
    p_cmp.add_argument("--capital", type=float, default=10_000.0)

    p_scan = sub.add_parser("scan", help="Analyze market regime and recommend strategy")
    p_scan.add_argument("--regime", choices=["mean_reverting", "trending", "volatile"], default="mean_reverting")
    p_scan.add_argument("--bars", type=int, default=240)

    p_dash = sub.add_parser("dashboard", help="Launch local interactive Strategy Lab web dashboard")
    p_dash.add_argument("--host", default="127.0.0.1")
    p_dash.add_argument("--port", type=int, default=8088)

    args = parser.parse_args(argv)

    if args.cmd == "dashboard":
        serve_dashboard(args.host, args.port)
        return 0

    if args.cmd == "scan":
        candles = generate_synthetic_candles(bars=args.bars, regime=args.regime)
        sig = analyze_market_regime(candles)
        print(json.dumps(asdict(sig), indent=2))
        return 0

    if args.cmd == "compare":
        candles = generate_synthetic_candles(bars=args.bars, regime=args.regime)
        rows = []
        for strat in STRATEGY_REGISTRY:
            res = BacktestEngine(BacktestConfig(strategy=strat, initial_capital=args.capital)).run(candles)
            rows.append(
                {
                    "strategy": strat,
                    "final_equity": res.final_equity,
                    "return_pct": res.total_return_pct,
                    "sharpe": res.sharpe_ratio,
                    "max_dd_pct": res.max_drawdown_pct,
                    "trades": res.total_trades,
                    "win_rate_pct": res.win_rate_pct,
                }
            )
        print(json.dumps({"regime": args.regime, "comparison": rows}, indent=2))
        return 0

    if args.cmd == "backtest":
        candles = load_candles_csv(args.csv) if args.csv else generate_synthetic_candles(bars=args.bars, regime=args.regime)
        cfg = BacktestConfig(
            symbol=args.symbol,
            strategy=args.strategy,
            initial_capital=args.capital,
            grids=args.grids,
        )
        res = BacktestEngine(cfg).run(candles)
        summary = {
            "symbol": res.symbol,
            "strategy": res.strategy,
            "final_equity": res.final_equity,
            "total_return_pct": res.total_return_pct,
            "sharpe_ratio": res.sharpe_ratio,
            "sortino_ratio": res.sortino_ratio,
            "max_drawdown_pct": res.max_drawdown_pct,
            "win_rate_pct": res.win_rate_pct,
            "profit_factor": res.profit_factor,
            "total_trades": res.total_trades,
            "halted": res.halted,
        }
        if args.out:
            html_p, json_p = export_tearsheet(res, args.out)
            summary["html_tearsheet"] = str(html_p)
            summary["json_metrics"] = str(json_p)
        print(json.dumps(summary, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
