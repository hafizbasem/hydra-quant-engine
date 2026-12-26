"""Algorithmic Grid Strategies: Arithmetic, Geometric, Fibonacci & ATR Volatility-Adaptive."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class GridLevel:
    index: int
    price: float
    allocation_weight: float


class BaseGridStrategy:
    name: str = "base"

    def build_levels(
        self, lower: float, upper: float, grids: int, atr_value: float | None = None
    ) -> list[GridLevel]:
        raise NotImplementedError


class ArithmeticGridStrategy(BaseGridStrategy):
    """Equal price-distance spacing across [lower, upper]."""

    name = "arithmetic"

    def build_levels(
        self, lower: float, upper: float, grids: int, atr_value: float | None = None
    ) -> list[GridLevel]:
        if lower <= 0 or upper <= lower or grids < 2:
            raise ValueError("Invalid grid range or count")
        step = (upper - lower) / (grids - 1)
        weight = 1.0 / grids
        return [GridLevel(i, round(lower + i * step, 6), weight) for i in range(grids)]


class GeometricGridStrategy(BaseGridStrategy):
    """Equal percentage-ratio spacing ideal for wide crypto volatility ranges."""

    name = "geometric"

    def build_levels(
        self, lower: float, upper: float, grids: int, atr_value: float | None = None
    ) -> list[GridLevel]:
        if lower <= 0 or upper <= lower or grids < 2:
            raise ValueError("Invalid grid range or count")
        ratio = (upper / lower) ** (1.0 / (grids - 1))
        weight = 1.0 / grids
        return [GridLevel(i, round(lower * (ratio**i), 6), weight) for i in range(grids)]


class FibonacciGridStrategy(BaseGridStrategy):
    """Golden-ratio weighted levels concentrating capital near structural retracements."""

    name = "fibonacci"
    RATIOS = (0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0)

    def build_levels(
        self, lower: float, upper: float, grids: int, atr_value: float | None = None
    ) -> list[GridLevel]:
        if lower <= 0 or upper <= lower or grids < 2:
            raise ValueError("Invalid grid range or count")
        span = upper - lower
        raw_ratios = list(self.RATIOS)
        while len(raw_ratios) < grids:
            # Subdivide largest gap smoothly
            gaps = [(raw_ratios[i + 1] - raw_ratios[i], i) for i in range(len(raw_ratios) - 1)]
            _, idx = max(gaps)
            raw_ratios.insert(idx + 1, (raw_ratios[idx] + raw_ratios[idx + 1]) / 2.0)
        selected = sorted(raw_ratios[:grids])
        weights = [1.0 + (1.0 - r) * 0.5 for r in selected]
        total_w = sum(weights)
        return [
            GridLevel(i, round(lower + span * r, 6), w / total_w)
            for i, (r, w) in enumerate(zip(selected, weights))
        ]


class VolatilityAdaptiveGridStrategy(BaseGridStrategy):
    """Dynamically calibrates grid band width around midpoint using ATR."""

    name = "volatility_adaptive"

    def __init__(self, atr_multiplier: float = 2.5) -> None:
        self.atr_multiplier = atr_multiplier

    def build_levels(
        self, lower: float, upper: float, grids: int, atr_value: float | None = None
    ) -> list[GridLevel]:
        if lower <= 0 or upper <= lower or grids < 2:
            raise ValueError("Invalid grid range or count")
        mid = (lower + upper) / 2.0
        if atr_value and atr_value > 0:
            half_band = max(atr_value * self.atr_multiplier, (upper - lower) * 0.25)
            eff_low = max(lower * 0.5, mid - half_band)
            eff_high = mid + half_band
        else:
            eff_low, eff_high = lower, upper
        ratio = math.exp(math.log(eff_high / eff_low) / (grids - 1))
        weight = 1.0 / grids
        return [GridLevel(i, round(eff_low * (ratio**i), 6), weight) for i in range(grids)]


STRATEGY_REGISTRY: dict[str, type[BaseGridStrategy]] = {
    "arithmetic": ArithmeticGridStrategy,
    "geometric": GeometricGridStrategy,
    "fibonacci": FibonacciGridStrategy,
    "volatility_adaptive": VolatilityAdaptiveGridStrategy,
}
