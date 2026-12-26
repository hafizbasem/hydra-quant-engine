"""Command-Line Interface for Hydra Quant Engine v2.5."""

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
from hydra_quant.montecarlo import run_monte_carlo
from hydra_quant.optimizer import walk_forward_optimize
from hydra_quant.portfolio import compute_risk_parity_portfolio
from hydra_quant.reporting import export_tearsheet
from hydra_quant.strategies import STRATEGY_REGISTRY
from hydra_quant.stress import run_stress_suite


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="hydra-quant",
        description="Hydra Quant Engine v2.5 — Quantitative Grid Backtester, Optimizer, Monte Carlo & Portfolio Lab",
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

    p_opt = sub.add_parser("optimize", help="Walk-forward hyperparameter search (train/test split)")
    p_opt.add_argument("--regime", choices=["mean_reverting", "trending", "volatile"], default="mean_reverting")
    p_opt.add_argument("--bars", type=int, default=360)
    p_opt.add_argument("--top", type=int, default=5)

    p_mc = sub.add_parser("montecarlo", help="Bootstrap Monte Carlo VaR/CVaR & ruin simulation")
    p_mc.add_argument("--strategy", choices=list(STRATEGY_REGISTRY.keys()), default="geometric")
    p_mc.add_argument("--paths", type=int, default=500)
    p_mc.add_argument("--bars", type=int, default=300)

    p_port = sub.add_parser("portfolio", help="Compute multi-asset inverse-volatility risk-parity weights")
    p_port.add_argument("--bars", type=int, default=240)

    p_stress = sub.add_parser("stress", help="Run 4 historical crisis stress scenarios (Flash Crash, Bear Winter, Vol Shock, Chop)")
    p_stress.add_argument("--strategy", choices=list(STRATEGY_REGISTRY.keys()), default="volatility_adaptive")
    p_stress.add_argument("--bars", type=int, default=240)

    p_dash = sub.add_parser("dashboard", help="Launch local interactive Strategy Lab web dashboard")
    p_dash.add_argument("--host", default="127.0.0.1")
    p_dash.add_argument("--port", type=int, default=8088)

    args = parser.parse_args(argv)

    if args.cmd == "dashboard":
        serve_dashboard(args.host, args.port)
        return 0

    if args.cmd == "scan":
        candles = generate_synthetic_candles(bars=args.bars, regime=args.regime)
        print(json.dumps(asdict(analyze_market_regime(candles)), indent=2))
        return 0

    if args.cmd == "optimize":
        candles = generate_synthetic_candles(bars=args.bars, regime=args.regime)
        ranked = walk_forward_optimize(candles)[: args.top]
        print(json.dumps({"regime": args.regime, "top_candidates": [asdict(c) for c in ranked]}, indent=2))
        return 0

    if args.cmd == "montecarlo":
        candles = generate_synthetic_candles(bars=args.bars, regime="mean_reverting")
        res = BacktestEngine(BacktestConfig(strategy=args.strategy)).run(candles)
        mc = run_monte_carlo(res.equity_curve, paths=args.paths, horizon_bars=args.bars)
        print(json.dumps(asdict(mc), indent=2))
        return 0

    if args.cmd == "portfolio":
        assets = {
            "BTC/USDT": [c.close for c in generate_synthetic_candles(args.bars, 65000.0, "mean_reverting", seed=11)],
            "ETH/USDT": [c.close for c in generate_synthetic_candles(args.bars, 3400.0, "trending", seed=22)],
            "SOL/USDT": [c.close for c in generate_synthetic_candles(args.bars, 165.0, "volatile", seed=33)],
        }
        alloc = compute_risk_parity_portfolio(assets)
        print(json.dumps(asdict(alloc), indent=2))
        return 0

    if args.cmd == "stress":
        suite = run_stress_suite(strategy=args.strategy, bars=args.bars)
        print(json.dumps({"strategy": args.strategy, "scenarios": [asdict(s) for s in suite]}, indent=2))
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
        candles = (
            load_candles_csv(args.csv)
            if args.csv
            else generate_synthetic_candles(bars=args.bars, regime=args.regime)
        )
        cfg = BacktestConfig(
            symbol=args.symbol,
            strategy=args.strategy,
            initial_capital=args.capital,
            grids=args.grids,
        )
        res = BacktestEngine(cfg).run(candles)
        summary: dict[str, object] = {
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
