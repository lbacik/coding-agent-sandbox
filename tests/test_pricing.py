from __future__ import annotations

import pytest

from sandbox_pricing.pricing import item_total, to_cents


def test_to_cents_rounds_to_nearest_cent() -> None:
    assert to_cents(19.995) == 2000


def test_to_cents_rounds_half_up() -> None:
    assert to_cents(1.005) == 101


def test_to_cents_rounds_half_up_at_eighth_dollar() -> None:
    assert to_cents(0.125) == 13


def test_to_cents_rounds_half_away_from_zero_for_negative_amounts() -> None:
    assert to_cents(-1.005) == -101


def test_item_total_multiplies_quantity_by_unit_price() -> None:
    assert item_total(3, 2.5) == 7.5


def test_item_total_rounds_to_two_decimals() -> None:
    assert item_total(3, 0.1) == 0.3


def test_highest_price_returns_largest_price() -> None:
    from sandbox_pricing.pricing import highest_price

    assert highest_price([3.5, 1.25, 2.0]) == 3.5


def test_highest_price_rejects_empty_prices() -> None:
    from sandbox_pricing.pricing import highest_price

    with pytest.raises(ValueError, match="prices"):
        highest_price([])
