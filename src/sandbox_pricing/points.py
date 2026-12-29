from __future__ import annotations

CENTS_PER_POINT = 100
MEMBER_FACTOR = 2


def points_for(total_cents: int, member: bool = False) -> int:
    if total_cents < 0:
        raise ValueError("total_cents must not be negative")

    points = total_cents // CENTS_PER_POINT
    return points * MEMBER_FACTOR if member else points
