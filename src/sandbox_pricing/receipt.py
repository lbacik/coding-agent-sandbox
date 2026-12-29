from __future__ import annotations

from dataclasses import dataclass, replace


def _is_whole(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _format_cents(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


def _single_line(name: str) -> str:
    # Render any embedded line break as a space so an item stays on
    # one physical line; consecutive breaks become a single space.
    single_line = " ".join(part for part in name.splitlines() if part)
    # Replace tabs and other control or non-printing characters with
    # a space: printed as-is they expand to a different width (or
    # shift the line), so padding counted in characters would no
    # longer align the amounts on a real terminal. The exception is
    # U+200C (zero-width non-joiner) and U+200D (zero-width joiner):
    # Python reports them as non-printing, but they are meaningful
    # parts of ordinary names and emoji sequences, and they neither
    # break the line nor expand on a terminal.
    return "".join(
        char
        if char == " " or char in "\u200c\u200d" or char.isprintable()
        else " "
        for char in single_line
    )


@dataclass(frozen=True)
class LineItem:
    name: str
    quantity: int
    unit_cents: int

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("name must not be empty or whitespace-only")
        if not _is_whole(self.quantity) or self.quantity < 1:
            raise ValueError("quantity must be a whole number of at least 1")
        if not _is_whole(self.unit_cents) or self.unit_cents < 0:
            raise ValueError("unit_cents must be a whole number of at least 0")

    @property
    def line_total_cents(self) -> int:
        return self.quantity * self.unit_cents


class Receipt:
    def __init__(self, discount_percent: int = 0) -> None:
        if not _is_whole(discount_percent) or not 0 <= discount_percent <= 100:
            raise ValueError(
                "discount_percent must be a whole number between 0 and 100"
            )
        self._discount_percent = discount_percent
        self._items: list[LineItem] = []

    @property
    def discount_percent(self) -> int:
        return self._discount_percent

    @property
    def items(self) -> list[LineItem]:
        return list(self._items)

    def add(self, item: LineItem) -> None:
        for index, existing in enumerate(self._items):
            if existing.name == item.name and existing.unit_cents == item.unit_cents:
                self._items[index] = replace(
                    existing, quantity=existing.quantity + item.quantity
                )
                return
        self._items.append(item)

    @property
    def subtotal_cents(self) -> int:
        return sum(item.line_total_cents for item in self._items)

    @property
    def discount_cents(self) -> int:
        # Round half up: amounts are non-negative, so adding half the
        # divisor (50) before floor-division rounds .5 up.
        return (self.subtotal_cents * self._discount_percent + 50) // 100

    @property
    def total_cents(self) -> int:
        return self.subtotal_cents - self.discount_cents

    def render(self, width: int = 40) -> str:
        if isinstance(width, bool) or not isinstance(width, int) or width < 20:
            raise ValueError("width must be a whole number of at least 20")

        lines: list[str] = []
        for item in self._items:
            lines.append(self._render_item_line(item, width))
        lines.append(self._render_line("Subtotal", self.subtotal_cents, width))
        if self.discount_cents != 0:
            lines.append(
                self._render_line("Discount", self.discount_cents, width)
            )
        lines.append(self._render_line("Total", self.total_cents, width))
        return "\n".join(lines)

    @staticmethod
    def _render_item_line(item: LineItem, width: int) -> str:
        amount = _format_cents(item.line_total_cents)
        # Reserve at least one space between the left text and the amount.
        max_left = width - len(amount) - 1
        if max_left < 1:
            raise ValueError("width is too small to render the amount")
        prefix = f"{item.quantity} x "
        # Keep the name as supplied (after _single_line): trailing
        # whitespace counts when deciding whether the name fits, so a
        # padded name that exceeds the available space is truncated
        # with "..." instead of silently losing its padding. A name
        # ending in a space may use that space as the separator
        # before the amount (e.g. "AB " at width 20): the amount
        # still does not meet a name character. Any other name must
        # leave the reserved separator space below, otherwise it
        # could merge visually with the amount (e.g. "ABCDEFGHIJK1"
        # at 1.00 and "ABCDEFGHIJK" at 11.00 would both render as
        # "...ABCDEFGHIJK11.00").
        name = _single_line(item.name)
        available = max_left - len(prefix)
        if available < 1:
            raise ValueError(
                "width is too small to render the quantity and amount"
            )
        if len(name) <= available:
            left = prefix + name
            return left.ljust(max_left) + " " + amount
        if len(name) == available + 1 and name.endswith(" "):
            # The trailing space is the separator before the amount.
            return prefix + name + amount
        # Only the name is truncated; three characters suffice for
        # the ellipsis alone, otherwise fail explicitly rather than
        # emit a misleading line. The ellipsis keeps the reserved
        # separator space before the amount, like _render_line.
        if available >= 3:
            truncated = name[: available - 3] + "..."
            return (prefix + truncated).ljust(max_left) + " " + amount
        raise ValueError(
            "width is too small to render the quantity, name and amount"
        )

    @staticmethod
    def _render_line(left: str, cents: int, width: int) -> str:
        amount = _format_cents(cents)
        # Reserve at least one space between the left text and the amount.
        max_left = width - len(amount) - 1
        if max_left < 1:
            raise ValueError("width is too small to render the amount")
        if len(left) > max_left:
            # Labels such as "Subtotal" must be shown intact; fail
            # explicitly rather than emit a truncated label.
            raise ValueError("width is too small to render the label and amount")
        return left.ljust(max_left) + " " + amount

    def __repr__(self) -> str:
        return (
            f"Receipt(discount_percent={self._discount_percent}, "
            f"items={self._items!r})"
        )
