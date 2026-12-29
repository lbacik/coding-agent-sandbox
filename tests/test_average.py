import pytest

from sandbox_pricing.average import average_cents


def test_average_is_rounded_down():
    assert average_cents([100, 201]) == 150


def test_empty_list_averages_to_zero():
    assert average_cents([]) == 0


def test_negative_price_is_refused():
    with pytest.raises(ValueError):
        average_cents([100, -1])
