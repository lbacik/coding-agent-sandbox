from __future__ import annotations

import pytest

from sandbox_pricing.shipping import shipping_cents


def test_light_parcel_costs_the_base_price() -> None:
    assert shipping_cents(2000, 1000) == 499


def test_each_started_step_adds_to_the_price() -> None:
    assert shipping_cents(2000, 1001) == 599
    assert shipping_cents(2000, 1500) == 599
    assert shipping_cents(2000, 1501) == 699


def test_large_order_ships_free() -> None:
    assert shipping_cents(7500, 3000) == 0


def test_free_shipping_starts_at_the_threshold() -> None:
    assert shipping_cents(4999, 1000) == 499
    assert shipping_cents(5000, 1000) == 0


def test_express_adds_to_the_standard_price() -> None:
    assert shipping_cents(2000, 1000, express=True) == 1499


def test_express_is_never_free() -> None:
    assert shipping_cents(5000, 1000, express=True) == 1000
    assert shipping_cents(7500, 3000, express=True) == 1000


def test_refuses_a_negative_total() -> None:
    with pytest.raises(ValueError, match="total_cents"):
        shipping_cents(-1, 1000)


def test_refuses_a_weight_below_one_gram() -> None:
    with pytest.raises(ValueError, match="weight_grams"):
        shipping_cents(2000, 0)
