"""Deterministic Event-Driven Backtesting Engine & Synthetic Regime Generator."""

from __future__ import annotations

import csv
import math
import random
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path

from hydra_quant.indicators import atr, realized_volatility, rsi
from hydra_quant.risk import RiskLimits, RiskManager
from hydra_quant.strategies import STRATEGY_REGISTRY, BaseGridStrategy


@dataclass(frozen=True)
class Candle:
    timestamp: int
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(frozen=True)
class TradeRecord:
    timestamp: int
    side: str
    price: float
    quantity: float
    fee_usd: float
    pnl_usd: float
    level_index: int


@dataclass(frozen=True)
class BacktestConfig:
    symbol: str = "BTC/USDT"
    strategy: str = "geometric"
    initial_capital: float = 10_000.0
    grids: int = 12
    range_pct: float = 0.14
    risk_limits: RiskLimits = field(default_factory=RiskLimits)


@dataclass
class BacktestResult:
    symbol: str
    strategy: str
    initial_capital: float
    final_equity: float
    total_return_pct: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown_pct: float
    win_rate_pct: float
    profit_factor: float
    total_trades: int
    total_fees_usd: float
    realized_vol_pct: float
    halted: bool
    halt_reason: str | None
    equity_curve: list[float]
    trades: list[TradeRecord]

    def to_dict(self) -> dict[str, object]:
        d = asdict(self)
        d["trades"] = [asdict(t) for t in self.trades]
        return d


def generate_synthetic_candles(
    bars: int = 360,
    start_price: float = 65_000.0,
    regime: str = "mean_reverting",
    seed: int = 42,
) -> list[Candle]:
    """Generates deterministic OHLCV series across mean-reverting, trending, or volatile regimes."""
    rng = random.Random(seed)
    candles: list[Candle] = []
    price = start_price
    anchor = start_price
    base_ts = 1_735_689_600  # 2025-01-01 UTC

    for i in range(bars):
        if regime == "trending":
            drift = 0.0006
            vol = 0.011
        elif regime == "volatile":
            drift = 0.0
            vol = 0.024
        else:
            # Mean-reverting wave + noise (ideal for grid evaluation)
            drift = 0.08 * math.log(anchor / price) + 0.004 * math.sin(i / 7.5)
            vol = 0.014

        ret = drift + rng.gauss(0.0, vol)
        open_p = price
        close_p = max(1.0, open_p * math.exp(ret))
        wick = abs(rng.gauss(0.0, vol * 0.65))
        high_p = max(open_p, close_p) * (1.0 + wick)
        low_p = max(0.5, min(open_p, close_p) * (1.0 - wick))
        volume = round(rng.uniform(80.0, 620.0) * (1.0 + abs(ret) * 20.0), 2)
        candles.append(
            Candle(
                timestamp=base_ts + i * 3600,
                open=round(open_p, 4),
                high=round(high_p, 4),
                low=round(low_p, 4),
                close=round(close_p, 4),
                volume=volume,
            )
        )
        price = close_p
    return candles


def load_candles_csv(csv_path: str | Path) -> list[Candle]:
    candles: list[Candle] = []
    with Path(csv_path).open("r", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for idx, row in enumerate(reader):
            candles.append(
                Candle(
                    timestamp=int(float(row.get("timestamp") or (1_735_689_600 + idx * 3600))),
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=float(row.get("volume") or 100.0),
                )
            )
    return candles


class BacktestEngine:
    """Runs deterministic grid-strategy simulations with slippage, fees, and circuit breakers."""

    def __init__(self, config: BacktestConfig) -> None:
        self.config = config
        if config.strategy not in STRATEGY_REGISTRY:
            raise ValueError(f"Unknown strategy '{config.strategy}'")
        self.strategy: BaseGridStrategy = STRATEGY_REGISTRY[config.strategy]()

    def run(self, candles: Sequence[Candle]) -> BacktestResult:
        if len(candles) < 30:
            raise ValueError("At least 30 candles are required for backtesting")

        closes = [c.close for c in candles]
        highs = [c.high for c in candles]
        lows = [c.low for c in candles]
        atr_vals = atr(highs, lows, closes, period=14)
        rsi_vals = rsi(closes, period=14)

        init_price = candles[0].close
        lower = init_price * (1.0 - self.config.range_pct)
        upper = init_price * (1.0 + self.config.range_pct)
        init_atr = next((a for a in atr_vals if a is not None), None)
        levels = self.strategy.build_levels(lower, upper, self.config.grids, atr_value=init_atr)

        risk = RiskManager(self.config.initial_capital, self.config.risk_limits)
        cash = self.config.initial_capital
        holdings_by_level: dict[int, tuple[float, float]] = {}  # level_idx -> (qty, entry_price)
        trades: list[TradeRecord] = []
        equity_curve: list[float] = []
        max_dd = 0.0
        total_fees = 0.0

        for idx, candle in enumerate(candles):
            total_qty = sum(q for q, _ in holdings_by_level.values())
            equity = cash + total_qty * candle.close
            dd = risk.update_equity(equity)
            max_dd = max(max_dd, dd)
            equity_curve.append(round(equity, 2))

            if risk.halted:
                continue

            cur_rsi = rsi_vals[idx]
            for lvl in levels:
                # Buy fill when low crosses grid level and level not currently open
                if lvl.index not in holdings_by_level and candle.low <= lvl.price <= candle.high:
                    # Slight RSI filter avoids buying extreme blow-off tops
                    if cur_rsi is not None and cur_rsi > 78.0:
                        continue
                    order_usd = self.config.initial_capital * lvl.allocation_weight * 0.85
                    cur_exposure = sum(q * candle.close for q, _ in holdings_by_level.values())
                    if cash >= order_usd and risk.can_open_position(equity, cur_exposure, order_usd):
                        fill = risk.effective_fill_price(lvl.price, "buy")
                        fee = risk.fee_usd(order_usd)
                        qty = (order_usd - fee) / fill
                        cash -= order_usd
                        total_fees += fee
                        holdings_by_level[lvl.index] = (qty, fill)
                        trades.append(
                            TradeRecord(candle.timestamp, "BUY", round(fill, 4), round(qty, 6), round(fee, 4), 0.0, lvl.index)
                        )

                # Sell fill on the next level above an open position
                if lvl.index in holdings_by_level and lvl.index + 1 < len(levels):
                    target_price = levels[lvl.index + 1].price
                    if candle.high >= target_price:
                        qty, entry = holdings_by_level.pop(lvl.index)
                        fill = risk.effective_fill_price(target_price, "sell")
                        gross = qty * fill
                        fee = risk.fee_usd(gross)
                        net = gross - fee
                        pnl = net - (qty * entry)
                        cash += net
                        total_fees += fee
                        trades.append(
                            TradeRecord(
                                candle.timestamp,
                                "SELL",
                                round(fill, 4),
                                round(qty, 6),
                                round(fee, 4),
                                round(pnl, 4),
                                lvl.index + 1,
                            )
                        )

        final_qty = sum(q for q, _ in holdings_by_level.values())
        final_equity = round(cash + final_qty * candles[-1].close, 2)
        total_ret_pct = round(((final_equity - self.config.initial_capital) / self.config.initial_capital) * 100.0, 2)

        # Bar returns for Sharpe & Sortino
        bar_rets = [
            (equity_curve[i] - equity_curve[i - 1]) / equity_curve[i - 1]
            for i in range(1, len(equity_curve))
            if equity_curve[i - 1] > 0
        ]
        sharpe = 0.0
        sortino = 0.0
        if len(bar_rets) > 2:
            mean_r = sum(bar_rets) / len(bar_rets)
            std_r = math.sqrt(sum((r - mean_r) ** 2 for r in bar_rets) / (len(bar_rets) - 1))
            if std_r > 0:
                sharpe = round((mean_r / std_r) * math.sqrt(24 * 365), 2)
            downside = [r for r in bar_rets if r < 0]
            if len(downside) > 1:
                down_std = math.sqrt(sum(r * r for r in downside) / len(downside))
                if down_std > 0:
                    sortino = round((mean_r / down_std) * math.sqrt(24 * 365), 2)

        sells = [t for t in trades if t.side == "SELL"]
        wins = [t.pnl_usd for t in sells if t.pnl_usd > 0]
        losses = [abs(t.pnl_usd) for t in sells if t.pnl_usd < 0]
        win_rate = round((len(wins) / len(sells)) * 100.0, 2) if sells else 0.0
        gross_win = sum(wins)
        gross_loss = sum(losses)
        profit_factor = round(gross_win / gross_loss, 2) if gross_loss > 0 else (99.0 if gross_win > 0 else 0.0)

        return BacktestResult(
            symbol=self.config.symbol,
            strategy=self.config.strategy,
            initial_capital=self.config.initial_capital,
            final_equity=final_equity,
            total_return_pct=total_ret_pct,
            sharpe_ratio=sharpe,
            sortino_ratio=sortino,
            max_drawdown_pct=round(max_dd * 100.0, 2),
            win_rate_pct=win_rate,
            profit_factor=profit_factor,
            total_trades=len(trades),
            total_fees_usd=round(total_fees, 2),
            realized_vol_pct=round(realized_volatility(closes) * 100.0, 2),
            halted=risk.halted,
            halt_reason=risk.halt_reason,
            equity_curve=equity_curve,
            trades=trades,
        )
