from __future__ import annotations


def quantity_discount_percent(quantity: int) -> int:
    """Return the discount in percent for buying ``quantity`` pieces of one item."""
    if quantity < 1:
        raise ValueError("quantity must be at least 1")
    if quantity >= 50:
        return 10
    if quantity >= 10:
        return 5
    return 0
