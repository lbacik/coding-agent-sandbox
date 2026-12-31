from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal


def to_cents(amount: float) -> int:
    # Round half up (away from zero) on the decimal value the float prints
    # as, rather than its binary representation or round()'s half-to-even.
    cents = Decimal(str(amount)) * 100
    return int(cents.to_integral_value(rounding=ROUND_HALF_UP))


def item_total(quantity: int, unit_price: float) -> float:
    return round(quantity * unit_price, 2)


def price_spread(prices: list[float]) -> float:
    if not prices:
        raise ValueError("prices must not be empty")
    return max(prices) - min(prices)


def receipt_total(lines: list[float], discount_percent: int = 0) -> float:
    if (
        isinstance(discount_percent, bool)
        or not isinstance(discount_percent, int)
        or not 0 <= discount_percent <= 100
    ):
        raise ValueError("discount_percent must be a whole number between 0 and 100")

    return to_cents(sum(lines) * (1 - discount_percent / 100)) / 100
