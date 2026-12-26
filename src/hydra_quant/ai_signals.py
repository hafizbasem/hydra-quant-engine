"""Deterministic Market Regime Scanner & Optional AI Signal Adapter."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from hydra_quant.backtest import Candle
from hydra_quant.indicators import atr, bollinger_bands, macd, realized_volatility, rsi


@dataclass(frozen=True)
class RegimeSignal:
    regime: str
    recommended_strategy: str
    rsi_14: float
    macd_histogram: float
    bollinger_width_pct: float
    atr_pct: float
    annualized_vol_pct: float
    confidence: float
    rationale: str


def analyze_market_regime(candles: Sequence[Candle]) -> RegimeSignal:
    """Classifies current market structure and selects the optimal grid strategy."""
    if len(candles) < 30:
        raise ValueError("Need at least 30 candles for regime analysis")
    closes = [c.close for c in candles]
    highs = [c.high for c in candles]
    lows = [c.low for c in candles]

    rsi_val = next((v for v in reversed(rsi(closes, 14)) if v is not None), 50.0)
    _, _, hist = macd(closes)
    macd_hist = next((v for v in reversed(hist) if v is not None), 0.0)
    upper, mid, lower = bollinger_bands(closes, 20)
    u = next((v for v in reversed(upper) if v is not None), closes[-1] * 1.02)
    m = next((v for v in reversed(mid) if v is not None), closes[-1])
    l = next((v for v in reversed(lower) if v is not None), closes[-1] * 0.98)
    bb_width = ((u - l) / m) * 100.0 if m > 0 else 0.0

    atr_v = next((v for v in reversed(atr(highs, lows, closes, 14)) if v is not None), 0.0)
    atr_pct = (atr_v / closes[-1]) * 100.0 if closes[-1] > 0 else 0.0
    vol_pct = realized_volatility(closes) * 100.0

    if atr_pct >= 2.2 or bb_width >= 10.0:
        return RegimeSignal(
            regime="HIGH_VOLATILITY",
            recommended_strategy="volatility_adaptive",
            rsi_14=round(rsi_val, 2),
            macd_histogram=round(macd_hist, 4),
            bollinger_width_pct=round(bb_width, 2),
            atr_pct=round(atr_pct, 2),
            annualized_vol_pct=round(vol_pct, 2),
            confidence=0.84,
            rationale="Elevated ATR & expanded Bollinger width favor ATR-adaptive geometric spacing.",
        )
    if rsi_val >= 62.0 and macd_hist > 0:
        return RegimeSignal(
            regime="UPTREND_MOMENTUM",
            recommended_strategy="geometric",
            rsi_14=round(rsi_val, 2),
            macd_histogram=round(macd_hist, 4),
            bollinger_width_pct=round(bb_width, 2),
            atr_pct=round(atr_pct, 2),
            annualized_vol_pct=round(vol_pct, 2),
            confidence=0.78,
            rationale="Positive momentum favors percentage-spaced geometric levels to capture upside.",
        )
    if rsi_val <= 38.0 and macd_hist < 0:
        return RegimeSignal(
            regime="OVERSOLD_PULLBACK",
            recommended_strategy="fibonacci",
            rsi_14=round(rsi_val, 2),
            macd_histogram=round(macd_hist, 4),
            bollinger_width_pct=round(bb_width, 2),
            atr_pct=round(atr_pct, 2),
            annualized_vol_pct=round(vol_pct, 2),
            confidence=0.76,
            rationale="Oversold zone favors Fibonacci retracement weighting near lower support bands.",
        )
    return RegimeSignal(
        regime="RANGE_BOUND",
        recommended_strategy="arithmetic",
        rsi_14=round(rsi_val, 2),
        macd_histogram=round(macd_hist, 4),
        bollinger_width_pct=round(bb_width, 2),
        atr_pct=round(atr_pct, 2),
        annualized_vol_pct=round(vol_pct, 2),
        confidence=0.81,
        rationale="Balanced oscillator structure is optimal for tight arithmetic grid harvesting.",
    )
