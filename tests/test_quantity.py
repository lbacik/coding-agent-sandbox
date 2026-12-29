import pytest

from sandbox_pricing.quantity import quantity_discount_percent


@pytest.mark.parametrize(
    ("quantity", "expected"),
    [(1, 0), (9, 0), (10, 5), (49, 5), (50, 10), (51, 10), (500, 10)],
)
def test_discount_by_quantity(quantity, expected):
    assert quantity_discount_percent(quantity) == expected


@pytest.mark.parametrize("quantity", [0, -1])
def test_quantity_below_one_is_refused(quantity):
    with pytest.raises(ValueError):
        quantity_discount_percent(quantity)
