from __future__ import annotations

import re

# A plain run of ASCII digits, or ASCII digits grouped with commas as
# thousands separators (1-3 digits, then groups of exactly 3), optionally
# followed by a decimal point and 1 or 2 ASCII digits. Using [0-9] rather
# than \d deliberately rejects non-ASCII digits, which both \d (in a str
# pattern) and int() would otherwise accept.
_PRICE_RE = re.compile(r"([0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.([0-9]{1,2}))?")


def parse_price(text: str) -> int:
    """Turn a price typed by a user into cents, exactly.

    Whitespace around the price is ignored. Commas are accepted only as
    thousands separators. More than two decimals, a sign, an exponent, a
    currency symbol, non-ASCII digits and empty text raise ``ValueError``.

    The conversion uses only string and integer arithmetic, never binary
    floating point, so the result in cents is exact.
    """
    if not isinstance(text, str):
        raise ValueError(f"invalid price: {text!r}")

    match = _PRICE_RE.fullmatch(text.strip())
    if match is None:
        raise ValueError(f"invalid price: {text!r}")

    whole_part, fraction_part = match.group(1), match.group(2) or ""
    whole_cents = int(whole_part.replace(",", "")) * 100
    # One decimal digit means tenths, so pad on the right to two digits.
    fraction_cents = int(fraction_part.ljust(2, "0")) if fraction_part else 0
    return whole_cents + fraction_cents
