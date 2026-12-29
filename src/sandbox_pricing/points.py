from __future__ import annotations

CENTS_PER_POINT = 100
MEMBER_FACTOR = 2
MAX_POINTS_PER_PURCHASE = 500


def points_for(total_cents: int, member: bool = False) -> int:
    if total_cents < 0:
        raise ValueError("total_cents must not be negative")

    points = total_cents // CENTS_PER_POINT
    if member:
        points *= MEMBER_FACTOR
    return min(points, MAX_POINTS_PER_PURCHASE)
