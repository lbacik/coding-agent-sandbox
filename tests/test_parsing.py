from __future__ import annotations

from typing import cast

import pytest

from sandbox_pricing.parsing import parse_price


@pytest.mark.parametrize(
    ("text", "expected_cents"),
    [
        ("12", 1200),
        ("12.5", 1250),
        ("12.50", 1250),
        ("1,234.50", 123450),
    ],
)
def test_parse_price_accepts_examples_from_spec(text: str, expected_cents: int) -> None:
    assert parse_price(text) == expected_cents


@pytest.mark.parametrize(
    ("text", "expected_cents"),
    [
        (" 12", 1200),
        ("12 ", 1200),
        ("  12.50  ", 1250),
        ("\t1,234.50\n", 123450),
    ],
)
def test_parse_price_ignores_surrounding_whitespace(
    text: str, expected_cents: int
) -> None:
    assert parse_price(text) == expected_cents


@pytest.mark.parametrize(
    ("text", "expected_cents"),
    [
        ("0", 0),
        ("0.05", 5),
        ("12.05", 1205),
        ("1234", 123400),
        ("1,234,567.89", 123456789),
        # Exactness: this value cannot be represented exactly as a float.
        ("123456789012345678.99", 12345678901234567899),
    ],
)
def test_parse_price_returns_exact_cents(text: str, expected_cents: int) -> None:
    assert parse_price(text) == expected_cents


@pytest.mark.parametrize(
    "text",
    [
        # Commas only as correct thousands separators.
        "1,23",
        "12,34.50",
        ",123",
        "1,2345",
        "1234,567",
        "1,,234",
        "1,23,456",
        # More than two decimals.
        "12.345",
        "12.999",
        "0.001",
        # A sign.
        "-12",
        "+12",
        "-12.50",
        "+0.5",
        # An exponent.
        "1e3",
        "12E2",
        "1e-2",
        # A currency symbol.
        "$12",
        "12$",
        "€12.50",
        "£1,234",
        # Non-ASCII digits.
        "١٢",
        "１２.５０",
        "१२",
        # Empty text.
        "",
        "   ",
        # Other malformed strict-format input.
        ".5",
        "12.",
        "12.5.0",
        "1_234",
        "12 34",
        "abc",
        "12a",
    ],
)
def test_parse_price_rejects_invalid(text: str) -> None:
    with pytest.raises(ValueError, match="invalid price"):
        parse_price(text)


@pytest.mark.parametrize("value", [None, 12, 12.5, True])
def test_parse_price_rejects_non_text(value: object) -> None:
    with pytest.raises(ValueError, match="invalid price"):
        parse_price(cast(str, value))
