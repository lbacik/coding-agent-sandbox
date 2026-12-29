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


@pytest.mark.parametrize(
    ("total_cents", "member", "expected"),
    [
        (50000, False, 500),
        (50100, False, 500),
        (25000, True, 500),
        (25100, True, 500),
    ],
)
def test_one_purchase_never_earns_more_than_500_points(total_cents, member, expected):
    assert points_for(total_cents, member=member) == expected


def test_negative_total_is_refused():
    with pytest.raises(ValueError):
        points_for(-1)
