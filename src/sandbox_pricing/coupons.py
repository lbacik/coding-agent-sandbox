from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime


class CouponError(Exception):
    """Base class for errors raised when a coupon cannot be applied."""


class CouponExpired(CouponError):
    """Raised when a coupon is used after its expiry date."""


class CouponNotApplicable(CouponError):
    """Raised when a coupon's minimum total has not been met."""


def _is_whole_number(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


@dataclass(frozen=True)
class Coupon:
    percent: int
    expires_on: date
    minimum_cents: int = 0
    max_discount_cents: int | None = None

    def __post_init__(self) -> None:
        if not _is_whole_number(self.percent) or not 1 <= self.percent <= 100:
            raise ValueError("percent must be a whole number between 1 and 100")
        if not isinstance(self.expires_on, date) or isinstance(
            self.expires_on, datetime
        ):
            raise ValueError("expires_on must be a date")
        if not _is_whole_number(self.minimum_cents) or self.minimum_cents < 0:
            raise ValueError("minimum_cents must be a whole number of at least 0")
        if self.max_discount_cents is not None and (
            not _is_whole_number(self.max_discount_cents)
            or self.max_discount_cents < 0
        ):
            raise ValueError(
                "max_discount_cents must be a whole number of at least 0 or None"
            )


def apply_coupon(total_cents: int, coupon: Coupon, today: date) -> int:
    """Return ``total_cents`` after applying ``coupon`` on ``today``.

    The coupon is valid through the whole day of ``expires_on``. The
    discount is rounded down to a whole cent and capped at
    ``max_discount_cents`` when a cap is set.
    """
    if not _is_whole_number(total_cents) or total_cents < 0:
        raise ValueError("total_cents must be a whole number of at least 0")
    if not isinstance(today, date) or isinstance(today, datetime):
        raise ValueError("today must be a date")
    if today > coupon.expires_on:
        raise CouponExpired(f"coupon expired on {coupon.expires_on.isoformat()}")
    if total_cents < coupon.minimum_cents:
        raise CouponNotApplicable(
            f"total_cents {total_cents} is below minimum_cents "
            f"{coupon.minimum_cents}"
        )

    discount_cents = (total_cents * coupon.percent) // 100
    if coupon.max_discount_cents is not None:
        discount_cents = min(discount_cents, coupon.max_discount_cents)
    return total_cents - discount_cents
