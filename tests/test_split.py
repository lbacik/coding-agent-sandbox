from __future__ import annotations

import pytest

from sandbox_pricing.split import split_bill


def test_split_bill_even_split() -> None:
    assert split_bill(900, 3) == [300, 300, 300]


def test_split_bill_remainder_gives_larger_shares_first() -> None:
    assert split_bill(1000, 3) == [334, 333, 333]


def test_split_bill_fewer_cents_than_people() -> None:
    assert split_bill(2, 3) == [1, 1, 0]


def test_split_bill_shares_sum_to_total() -> None:
    shares = split_bill(1001, 4)
    assert shares == [251, 250, 250, 250]
    assert sum(shares) == 1001


def test_split_bill_rejects_negative_total_cents() -> None:
    with pytest.raises(ValueError, match="total_cents"):
        split_bill(-1, 3)


def test_split_bill_rejects_people_below_one() -> None:
    with pytest.raises(ValueError, match="people"):
        split_bill(1000, 0)
