from __future__ import annotations

BASE_CENTS = 499
INCLUDED_GRAMS = 1000
STEP_GRAMS = 500
STEP_CENTS = 100
EXPRESS_CENTS = 1000
FREE_FROM_CENTS = 5000


def shipping_cents(total_cents: int, weight_grams: int, express: bool = False) -> int:
    if total_cents < 0:
        raise ValueError("total_cents must not be negative")
    if weight_grams < 1:
        raise ValueError("weight_grams must be at least 1")

    extra_grams = max(0, weight_grams - INCLUDED_GRAMS)
    steps = (extra_grams + STEP_GRAMS - 1) // STEP_GRAMS
    standard = BASE_CENTS + steps * STEP_CENTS
    if total_cents >= FREE_FROM_CENTS:
        standard = 0

    return standard + EXPRESS_CENTS if express else standard
