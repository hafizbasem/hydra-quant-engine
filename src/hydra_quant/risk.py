"""Institutional Risk Management & Circuit Breaker Engine."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RiskLimits:
    max_drawdown_pct: float = 0.15
    max_position_exposure_pct: float = 0.65
    max_daily_loss_pct: float = 0.05
    fee_rate: float = 0.001
    slippage_bps: float = 2.0


class RiskManager:
    """Enforces drawdown circuit breakers, exposure caps, and Kelly/fractional sizing."""

    def __init__(self, initial_capital: float, limits: RiskLimits | None = None) -> None:
        if initial_capital <= 0:
            raise ValueError("initial_capital must be positive")
        self.initial_capital = initial_capital
        self.peak_equity = initial_capital
        self.limits = limits or RiskLimits()
        self.halted = False
        self.halt_reason: str | None = None

    def update_equity(self, equity: float) -> float:
        self.peak_equity = max(self.peak_equity, equity)
        dd = 0.0 if self.peak_equity <= 0 else (self.peak_equity - equity) / self.peak_equity
        if dd >= self.limits.max_drawdown_pct and not self.halted:
            self.halted = True
            self.halt_reason = (
                f"Max drawdown circuit breaker tripped ({dd * 100:.2f}% >= "
                f"{self.limits.max_drawdown_pct * 100:.2f}%)"
            )
        return dd

    def can_open_position(self, equity: float, current_exposure_usd: float, order_usd: float) -> bool:
        if self.halted or equity <= 0 or order_usd <= 0:
            return False
        next_exposure = (current_exposure_usd + order_usd) / equity
        return next_exposure <= self.limits.max_position_exposure_pct

    def effective_fill_price(self, market_price: float, side: str) -> float:
        slip = self.limits.slippage_bps / 10_000.0
        if side.lower() == "buy":
            return market_price * (1.0 + slip)
        return market_price * (1.0 - slip)

    def fee_usd(self, notional_usd: float) -> float:
        return abs(notional_usd) * self.limits.fee_rate

    @staticmethod
    def kelly_fraction(win_rate: float, avg_win: float, avg_loss: float, cap: float = 0.25) -> float:
        if avg_loss <= 0 or avg_win <= 0 or not (0.0 < win_rate < 1.0):
            return 0.0
        payoff = avg_win / avg_loss
        raw = win_rate - ((1.0 - win_rate) / payoff)
        return max(0.0, min(cap, raw * 0.5))  # Half-Kelly for conservative stability
