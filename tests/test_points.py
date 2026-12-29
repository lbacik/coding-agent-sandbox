import pytest

from sandbox_pricing.points import points_for


@pytest.mark.parametrize(
    ("total_cents", "expected"),
    [(0, 0), (99, 0), (100, 1), (199, 1), (200, 2)],
)
def test_one_point_for_every_full_100_cents(total_cents, expected):
    assert points_for(total_cents) == expected


def test_member_earns_twice_as_many_points():
    assert points_for(199, member=True) == 2
    assert points_for(1000, member=True) == 20


def test_negative_total_is_refused():
    with pytest.raises(ValueError):
        points_for(-1)
