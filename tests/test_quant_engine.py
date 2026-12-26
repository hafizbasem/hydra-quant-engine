"""Comprehensive unit & integration tests for Hydra Quant Engine v2.0."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from hydra_quant.ai_signals import analyze_market_regime
from hydra_quant.backtest import BacktestConfig, BacktestEngine, generate_synthetic_candles
from hydra_quant.cli import main as cli_main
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
from hydra_quant.reporting import export_tearsheet, render_html_tearsheet
from hydra_quant.risk import RiskLimits, RiskManager
from hydra_quant.strategies import (
    ArithmeticGridStrategy,
    FibonacciGridStrategy,
    GeometricGridStrategy,
    VolatilityAdaptiveGridStrategy,
)


def test_sma_and_ema_lengths_and_values() -> None:
    vals = [10.0, 20.0, 30.0, 40.0, 50.0]
    s = sma(vals, 3)
    e = ema(vals, 3)
    assert s[:2] == [None, None]
    assert s[2] == pytest.approx(20.0)
    assert s[4] == pytest.approx(40.0)
    assert e[2] == pytest.approx(20.0)
    assert e[4] is not None and e[4] > s[2]


def test_rsi_bounds() -> None:
    candles = generate_synthetic_candles(bars=80, regime="mean_reverting", seed=7)
    r = rsi([c.close for c in candles], period=14)
    valid = [x for x in r if x is not None]
    assert len(valid) > 60
    assert all(0.0 <= x <= 100.0 for x in valid)


def test_macd_bollinger_atr_vwap_volatility() -> None:
    candles = generate_synthetic_candles(bars=100, regime="volatile", seed=11)
    closes = [c.close for c in candles]
    highs = [c.high for c in candles]
    lows = [c.low for c in candles]
    vols = [c.volume for c in candles]

    line, sig, hist = macd(closes)
    assert any(v is not None for v in line)
    assert any(v is not None for v in sig)
    assert any(v is not None for v in hist)

    up, mid, lo = bollinger_bands(closes, 20)
    for u, m, l in zip(up, mid, lo):
        if u is not None and m is not None and l is not None:
            assert u >= m >= l

    a = atr(highs, lows, closes, 14)
    assert all(v > 0 for v in a if v is not None)

    vw = vwap(highs, lows, closes, vols)
    assert len(vw) == len(candles)
    assert realized_volatility(closes) > 0.0


@pytest.mark.parametrize(
    "cls",
    [
        ArithmeticGridStrategy,
        GeometricGridStrategy,
        FibonacciGridStrategy,
        VolatilityAdaptiveGridStrategy,
    ],
)
def test_all_grid_strategies_produce_monotonic_levels(cls: type) -> None:
    strat = cls()
    levels = strat.build_levels(lower=50_000.0, upper=70_000.0, grids=10, atr_value=950.0)
    assert len(levels) == 10
    prices = [lvl.price for lvl in levels]
    assert prices == sorted(prices)
    assert sum(lvl.allocation_weight for lvl in levels) == pytest.approx(1.0, rel=1e-4)


def test_risk_manager_drawdown_breaker_and_kelly() -> None:
    rm = RiskManager(10_000.0, RiskLimits(max_drawdown_pct=0.10, max_position_exposure_pct=0.50))
    assert rm.can_open_position(10_000.0, 2_000.0, 2_500.0) is True
    assert rm.can_open_position(10_000.0, 4_000.0, 2_000.0) is False
    rm.update_equity(12_000.0)
    assert rm.halted is False
    dd = rm.update_equity(10_500.0)  # 12.5% drawdown from peak 12k
    assert dd > 0.10
    assert rm.halted is True
    assert rm.can_open_position(10_500.0, 0.0, 100.0) is False
    assert 0.0 < RiskManager.kelly_fraction(0.6, 2.0, 1.0) <= 0.25


@pytest.mark.parametrize("strategy", ["arithmetic", "geometric", "fibonacci", "volatility_adaptive"])
def test_backtest_engine_executes_trades_and_computes_metrics(strategy: str) -> None:
    candles = generate_synthetic_candles(bars=240, regime="mean_reverting", seed=42)
    res = BacktestEngine(BacktestConfig(strategy=strategy, grids=12)).run(candles)
    assert res.final_equity > 0
    assert len(res.equity_curve) == 240
    assert res.total_trades > 0
    assert res.max_drawdown_pct >= 0.0


def test_regime_analyzer_and_html_tearsheet_export(tmp_path: Path) -> None:
    candles = generate_synthetic_candles(bars=180, regime="volatile", seed=99)
    sig = analyze_market_regime(candles)
    assert sig.recommended_strategy in {"arithmetic", "geometric", "fibonacci", "volatility_adaptive"}

    res = BacktestEngine(BacktestConfig(strategy=sig.recommended_strategy)).run(candles)
    html_str = render_html_tearsheet(res)
    assert "<svg" in html_str and "Hydra Quant Engine" in html_str

    html_p, json_p = export_tearsheet(res, tmp_path)
    assert html_p.is_file() and json_p.is_file()
    parsed = json.loads(json_p.read_text(encoding="utf-8"))
    assert parsed["strategy"] == sig.recommended_strategy


def test_cli_backtest_compare_and_scan(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    assert cli_main(["scan", "--bars", "120"]) == 0
    out_scan = json.loads(capsys.readouterr().out)
    assert "recommended_strategy" in out_scan

    assert cli_main(["compare", "--bars", "120"]) == 0
    out_cmp = json.loads(capsys.readouterr().out)
    assert len(out_cmp["comparison"]) == 4

    assert cli_main(["backtest", "--bars", "120", "--out", str(tmp_path)]) == 0
    out_bt = json.loads(capsys.readouterr().out)
    assert Path(out_bt["html_tearsheet"]).is_file()


def test_monte_carlo_walk_forward_and_risk_parity_portfolio(capsys: pytest.CaptureFixture[str]) -> None:
    from hydra_quant.montecarlo import run_monte_carlo
    from hydra_quant.optimizer import walk_forward_optimize
    from hydra_quant.portfolio import compute_risk_parity_portfolio

    candles = generate_synthetic_candles(bars=200, regime="mean_reverting", seed=42)
    res = BacktestEngine(BacktestConfig(strategy="geometric")).run(candles)

    mc = run_monte_carlo(res.equity_curve, paths=200, horizon_bars=120, seed=7)
    assert mc.p05_equity <= mc.p50_equity <= mc.p95_equity
    assert mc.var_95_pct >= 0.0 and mc.cvar_95_pct >= mc.var_95_pct

    opt = walk_forward_optimize(candles, strategies=("arithmetic", "geometric"), grid_counts=(8, 12), range_pcts=(0.12,))
    assert len(opt) == 4
    assert opt[0].composite_score >= opt[-1].composite_score

    assets = {
        "BTC/USDT": [c.close for c in generate_synthetic_candles(120, 65000.0, "mean_reverting", seed=1)],
        "ETH/USDT": [c.close for c in generate_synthetic_candles(120, 3400.0, "trending", seed=2)],
        "SOL/USDT": [c.close for c in generate_synthetic_candles(120, 165.0, "volatile", seed=3)],
    }
    alloc = compute_risk_parity_portfolio(assets)
    assert sum(alloc.weights.values()) == pytest.approx(1.0, abs=1e-3)
    assert alloc.diversification_ratio >= 1.0

    assert cli_main(["montecarlo", "--paths", "100", "--bars", "120"]) == 0
    assert "var_95_pct" in json.loads(capsys.readouterr().out)

    assert cli_main(["portfolio", "--bars", "120"]) == 0
    assert "diversification_ratio" in json.loads(capsys.readouterr().out)


def test_crisis_stress_suite_and_binance_dry_run_preview(capsys: pytest.CaptureFixture[str]) -> None:
    from hydra_quant.exchange import BinanceRestClient
    from hydra_quant.stress import run_stress_suite

    suite = run_stress_suite(strategy="volatility_adaptive", bars=180)
    assert len(suite) == 4
    assert {s.scenario for s in suite} == {"flash_crash", "bear_winter", "volatility_shock", "choppy_sideways"}

    client = BinanceRestClient(api_key="test_key", api_secret="test_secret", testnet=True)
    preview = client.build_limit_order_preview("BTC/USDT", "BUY", 0.05, 62000.0)
    assert preview.testnet is True
    assert preview.signed is True
    assert "signature=" in preview.query_preview
    assert preview.endpoint.startswith("https://testnet.binance.vision")

    assert cli_main(["stress", "--strategy", "geometric", "--bars", "160"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert len(out["scenarios"]) == 4
