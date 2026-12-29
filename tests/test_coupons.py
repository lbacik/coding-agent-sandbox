from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import date, datetime, timedelta

import pytest

from sandbox_pricing.coupons import (
    Coupon,
    CouponError,
    CouponExpired,
    CouponNotApplicable,
    apply_coupon,
)

EXPIRES_ON = date(2030, 6, 15)
LAST_VALID_DAY = EXPIRES_ON
DAY_AFTER_EXPIRY = EXPIRES_ON + timedelta(days=1)
DAY_BEFORE_EXPIRY = EXPIRES_ON - timedelta(days=1)


def make_coupon(**overrides: object) -> Coupon:
    kwargs: dict[str, object] = {"percent": 10, "expires_on": EXPIRES_ON}
    kwargs.update(overrides)
    return Coupon(**kwargs)  # type: ignore[arg-type]


# --- Construction and defaults -------------------------------------------


def test_defaults_minimum_and_cap() -> None:
    coupon = make_coupon()
    assert coupon.minimum_cents == 0
    assert coupon.max_discount_cents is None


def test_coupon_is_frozen() -> None:
    coupon = make_coupon()
    with pytest.raises(FrozenInstanceError):
        coupon.percent = 20  # type: ignore[misc]


@pytest.mark.parametrize("percent", [0, 101, -1, 200])
def test_percent_out_of_range_raises_value_error(percent: int) -> None:
    with pytest.raises(ValueError, match="percent"):
        make_coupon(percent=percent)


@pytest.mark.parametrize("percent", [1, 100])
def test_percent_at_bounds_is_valid(percent: int) -> None:
    assert make_coupon(percent=percent).percent == percent


@pytest.mark.parametrize("percent", [10.5, "10", True, None])
def test_percent_must_be_a_whole_number(percent: object) -> None:
    with pytest.raises(ValueError, match="percent"):
        make_coupon(percent=percent)


@pytest.mark.parametrize("expires_on", ["2030-06-15", 20300615, None])
def test_expires_on_must_be_a_date(expires_on: object) -> None:
    with pytest.raises(ValueError, match="expires_on"):
        make_coupon(expires_on=expires_on)


def test_expires_on_rejects_datetime() -> None:
    with pytest.raises(ValueError, match="expires_on"):
        make_coupon(expires_on=datetime(2030, 6, 15, 12, 0))


@pytest.mark.parametrize("minimum_cents", [-1, -100])
def test_negative_minimum_raises_value_error(minimum_cents: int) -> None:
    with pytest.raises(ValueError, match="minimum_cents"):
        make_coupon(minimum_cents=minimum_cents)


@pytest.mark.parametrize("minimum_cents", [10.5, "100", True])
def test_minimum_must_be_a_whole_number(minimum_cents: object) -> None:
    with pytest.raises(ValueError, match="minimum_cents"):
        make_coupon(minimum_cents=minimum_cents)


@pytest.mark.parametrize("max_discount_cents", [-1, -500])
def test_negative_max_discount_raises_value_error(max_discount_cents: int) -> None:
    with pytest.raises(ValueError, match="max_discount_cents"):
        make_coupon(max_discount_cents=max_discount_cents)


@pytest.mark.parametrize("max_discount_cents", [10.5, "100", False])
def test_max_discount_must_be_a_whole_number_or_none(
    max_discount_cents: object,
) -> None:
    with pytest.raises(ValueError, match="max_discount_cents"):
        make_coupon(max_discount_cents=max_discount_cents)


# --- Expiry ----------------------------------------------------------------


def test_coupon_valid_on_last_day_before_expiry() -> None:
    assert apply_coupon(1000, make_coupon(), DAY_BEFORE_EXPIRY) == 900


def test_coupon_valid_through_whole_last_valid_day() -> None:
    assert apply_coupon(1000, make_coupon(), LAST_VALID_DAY) == 900


def test_coupon_expired_from_day_after_expiry() -> None:
    with pytest.raises(CouponExpired):
        apply_coupon(1000, make_coupon(), DAY_AFTER_EXPIRY)


def test_coupon_expired_well_after_expiry() -> None:
    with pytest.raises(CouponExpired):
        apply_coupon(1000, make_coupon(), EXPIRES_ON + timedelta(days=365))


def test_expired_coupon_error_is_a_coupon_error() -> None:
    with pytest.raises(CouponError):
        apply_coupon(1000, make_coupon(), DAY_AFTER_EXPIRY)


# --- Minimum ---------------------------------------------------------------


def test_total_at_exact_minimum_is_accepted() -> None:
    coupon = make_coupon(minimum_cents=1000)
    assert apply_coupon(1000, coupon, DAY_BEFORE_EXPIRY) == 900


def test_total_below_minimum_raises_not_applicable() -> None:
    coupon = make_coupon(minimum_cents=1000)
    with pytest.raises(CouponNotApplicable):
        apply_coupon(999, coupon, DAY_BEFORE_EXPIRY)


def test_not_applicable_error_is_a_coupon_error() -> None:
    coupon = make_coupon(minimum_cents=1000)
    with pytest.raises(CouponError):
        apply_coupon(999, coupon, DAY_BEFORE_EXPIRY)


def test_zero_total_meets_default_minimum() -> None:
    assert apply_coupon(0, make_coupon(), DAY_BEFORE_EXPIRY) == 0


def test_negative_total_below_default_minimum_raises_not_applicable() -> None:
    with pytest.raises(CouponNotApplicable):
        apply_coupon(-1, make_coupon(), DAY_BEFORE_EXPIRY)


@pytest.mark.parametrize("total_cents", [10.5, "100", True, None])
def test_total_must_be_a_whole_number(total_cents: object) -> None:
    with pytest.raises(ValueError, match="total_cents"):
        apply_coupon(total_cents, make_coupon(), DAY_BEFORE_EXPIRY)  # type: ignore[arg-type]


# --- Discount, rounding and cap --------------------------------------------


def test_discount_is_percent_off_total() -> None:
    assert apply_coupon(2000, make_coupon(percent=25), DAY_BEFORE_EXPIRY) == 1500


def test_hundred_percent_coupon_returns_zero() -> None:
    assert apply_coupon(1234, make_coupon(percent=100), DAY_BEFORE_EXPIRY) == 0


def test_discount_is_rounded_down_to_whole_cent() -> None:
    # 10% of 999 cents is 99.9 cents, rounded down to 99.
    assert apply_coupon(999, make_coupon(percent=10), DAY_BEFORE_EXPIRY) == 900


def test_discount_rounding_down_for_small_total() -> None:
    # 33% of 101 cents is 33.33 cents, rounded down to 33.
    assert apply_coupon(101, make_coupon(percent=33), DAY_BEFORE_EXPIRY) == 68


def test_discount_at_exact_cap_is_applied_in_full() -> None:
    # 10% of 2000 is exactly the 200-cent cap.
    coupon = make_coupon(percent=10, max_discount_cents=200)
    assert apply_coupon(2000, coupon, DAY_BEFORE_EXPIRY) == 1800


def test_discount_above_cap_is_clipped_to_cap() -> None:
    # 10% of 5000 would be 500, but the cap limits it to 200.
    coupon = make_coupon(percent=10, max_discount_cents=200)
    assert apply_coupon(5000, coupon, DAY_BEFORE_EXPIRY) == 4800


def test_discount_below_cap_is_not_clipped() -> None:
    coupon = make_coupon(percent=10, max_discount_cents=200)
    assert apply_coupon(1000, coupon, DAY_BEFORE_EXPIRY) == 900


def test_no_cap_by_default() -> None:
    assert apply_coupon(10000, make_coupon(percent=50), DAY_BEFORE_EXPIRY) == 5000


# --- Exception hierarchy ----------------------------------------------------


def test_exceptions_are_subclasses_of_coupon_error() -> None:
    assert issubclass(CouponExpired, CouponError)
    assert issubclass(CouponNotApplicable, CouponError)
