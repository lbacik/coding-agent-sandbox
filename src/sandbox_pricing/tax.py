from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, localcontext


def add_tax(net_cents: int, rate_percent: int | Decimal) -> int:
    """Return the gross amount in cents after adding tax to ``net_cents``.

    The tax amount is rounded half up to a whole cent. ``net_cents`` must
    be a non-negative ``int`` and ``rate_percent`` must be an ``int`` or
    ``Decimal`` between 0 and 100 inclusive; anything else (including
    ``bool`` and ``float``) raises ``ValueError``.
    """
    if (
        isinstance(net_cents, bool)
        or not isinstance(net_cents, int)
        or net_cents < 0
    ):
        raise ValueError("net_cents must be a non-negative int")

    rate_error = "rate_percent must be an int or Decimal between 0 and 100"
    if isinstance(rate_percent, bool) or not isinstance(
        rate_percent, (int, Decimal)
    ):
        raise ValueError(rate_error)

    rate = rate_percent if isinstance(rate_percent, Decimal) else Decimal(rate_percent)
    if not rate.is_finite() or rate < 0 or rate > 100:
        raise ValueError(rate_error)

    # Give the working context enough significant digits to hold the exact
    # product of net_cents and the rate, whatever their sizes, so the
    # half-up rounding below is never decided on a prematurely rounded
    # intermediate. All arithmetic is Decimal; no float is involved.
    precision = max(
        28,
        len(str(net_cents)) + len(rate.as_tuple().digits) + 2,
    )
    with localcontext() as ctx:
        ctx.prec = precision
        tax_cents = (Decimal(net_cents) * rate / Decimal(100)).quantize(
            Decimal("1"), rounding=ROUND_HALF_UP
        )

    return net_cents + int(tax_cents)
