from __future__ import annotations

from decimal import Decimal

import pytest

from sandbox_pricing.tax import add_tax


def test_add_tax_rounds_half_up_tax_of_two_and_a_half_cents() -> None:
    assert add_tax(50, 5) == 53


def test_add_tax_rounds_half_up_tax_of_half_a_cent() -> None:
    assert add_tax(10, 5) == 11


def test_add_tax_rounds_down_below_half_a_cent() -> None:
    # Tax is 2.4 cents, which rounds down to 2 cents.
    assert add_tax(48, 5) == 50


def test_add_tax_rounds_up_above_half_a_cent() -> None:
    # Tax is 2.55 cents, which rounds up to 3 cents.
    assert add_tax(51, 5) == 54


def test_add_tax_with_exact_tax() -> None:
    assert add_tax(100, 5) == 105


def test_add_tax_with_decimal_rate() -> None:
    # Tax is 75 cents exactly.
    assert add_tax(1000, Decimal("7.5")) == 1075


def test_add_tax_with_decimal_rate_rounds_half_up() -> None:
    # Tax is 2.5 cents, which rounds up to 3 cents.
    assert add_tax(100, Decimal("2.5")) == 103


def test_add_tax_with_zero_net() -> None:
    assert add_tax(0, 5) == 0
    assert add_tax(0, Decimal("7.5")) == 0


def test_add_tax_result_is_int() -> None:
    result = add_tax(50, 5)
    assert type(result) is int


def test_add_tax_handles_large_amounts_exactly() -> None:
    # Tax on this amount at 7% is 8641975230864197523086419752.3 cents,
    # which rounds down; exactness must survive beyond 28 significant digits.
    assert add_tax(123456789012345678901234567890, 7) == 132098764243209876424320987642


@pytest.mark.parametrize(
    "rate_percent",
    [0, Decimal("0"), Decimal("0.00")],
)
def test_add_tax_rate_lower_bound_returns_net_unchanged(
    rate_percent: int | Decimal,
) -> None:
    assert add_tax(123, rate_percent) == 123


@pytest.mark.parametrize(
    "rate_percent",
    [100, Decimal("100"), Decimal("100.00")],
)
def test_add_tax_rate_upper_bound_doubles_net(
    rate_percent: int | Decimal,
) -> None:
    assert add_tax(123, rate_percent) == 246


@pytest.mark.parametrize(
    "net_cents",
    [
        -1,
        -100,
        True,
        False,
        10.0,
        10.5,
        0.0,
        "100",
        Decimal("100"),
        None,
        [100],
        (100,),
    ],
)
def test_add_tax_rejects_invalid_net(
    net_cents: object,
) -> None:
    with pytest.raises(ValueError, match="net_cents"):
        add_tax(net_cents, 5)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "rate_percent",
    [
        -1,
        101,
        Decimal("-1"),
        Decimal("-0.01"),
        Decimal("100.01"),
        Decimal("101"),
        True,
        False,
        5.0,
        2.5,
        0.0,
        100.0,
        "5",
        None,
        [5],
        (5,),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_add_tax_rejects_invalid_rate(
    rate_percent: object,
) -> None:
    with pytest.raises(ValueError, match="rate_percent"):
        add_tax(100, rate_percent)  # type: ignore[arg-type]
