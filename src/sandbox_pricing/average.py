from __future__ import annotations


def average_cents(prices: list[int]) -> int:
    if any(price < 0 for price in prices):
        raise ValueError("prices must not be negative")
    if not prices:
        return 0
    return sum(prices) // len(prices)
