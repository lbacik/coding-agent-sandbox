from __future__ import annotations


def split_bill(total_cents: int, people: int) -> list[int]:
    if total_cents < 0:
        raise ValueError("total_cents must not be negative")
    if people < 1:
        raise ValueError("people must be at least 1")

    base, remainder = divmod(total_cents, people)
    return [base + 1] * remainder + [base] * (people - remainder)
