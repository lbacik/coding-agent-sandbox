from __future__ import annotations

import dataclasses

import pytest

from sandbox_pricing.receipt import LineItem, Receipt


# --- LineItem ---------------------------------------------------------------


def test_line_item_stores_name_quantity_and_unit_cents() -> None:
    item = LineItem("Apple", 2, 150)

    assert item.name == "Apple"
    assert item.quantity == 2
    assert item.unit_cents == 150


def test_line_item_is_frozen() -> None:
    item = LineItem("Apple", 1, 100)

    with pytest.raises(dataclasses.FrozenInstanceError):
        item.quantity = 3  # type: ignore[misc]


@pytest.mark.parametrize("name", ["", "   ", "\t\n"])
def test_line_item_rejects_empty_or_whitespace_only_name(name: str) -> None:
    with pytest.raises(ValueError):
        LineItem(name, 1, 100)


@pytest.mark.parametrize("quantity", [0, -1, -100])
def test_line_item_rejects_quantity_below_one(quantity: int) -> None:
    with pytest.raises(ValueError):
        LineItem("Apple", quantity, 100)


def test_line_item_rejects_negative_price() -> None:
    with pytest.raises(ValueError):
        LineItem("Apple", 1, -1)


def test_line_item_allows_zero_price() -> None:
    assert LineItem("Free sample", 1, 0).unit_cents == 0


@pytest.mark.parametrize("quantity", [1.5, "2", True, None])
def test_line_item_rejects_non_integer_quantity(quantity: object) -> None:
    with pytest.raises(ValueError):
        LineItem("Apple", quantity, 100)  # type: ignore[arg-type]


@pytest.mark.parametrize("unit_cents", [9.99, "100", False, None])
def test_line_item_rejects_non_integer_price(unit_cents: object) -> None:
    with pytest.raises(ValueError):
        LineItem("Apple", 1, unit_cents)  # type: ignore[arg-type]


# --- Receipt.add / items ----------------------------------------------------


def test_add_appends_items_in_insertion_order() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Bread", 1, 275))
    receipt.add(LineItem("Apple", 2, 150))

    assert receipt.items == [
        LineItem("Bread", 1, 275),
        LineItem("Apple", 2, 150),
    ]


def test_add_same_name_and_price_merges_quantity() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Apple", 2, 150))
    receipt.add(LineItem("Apple", 3, 150))

    assert receipt.items == [LineItem("Apple", 5, 150)]


def test_add_same_name_different_price_is_separate_line() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Apple", 2, 150))
    receipt.add(LineItem("Apple", 1, 175))

    assert receipt.items == [
        LineItem("Apple", 2, 150),
        LineItem("Apple", 1, 175),
    ]


def test_add_different_name_same_price_is_separate_line() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Apple", 1, 150))
    receipt.add(LineItem("Pear", 1, 150))

    assert receipt.items == [
        LineItem("Apple", 1, 150),
        LineItem("Pear", 1, 150),
    ]


def test_merging_keeps_original_position() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Apple", 1, 150))
    receipt.add(LineItem("Bread", 1, 275))
    receipt.add(LineItem("Apple", 2, 150))

    assert receipt.items == [
        LineItem("Apple", 3, 150),
        LineItem("Bread", 1, 275),
    ]


def test_items_returned_value_can_be_changed_without_changing_receipt() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Apple", 1, 150))

    returned = receipt.items
    returned.append(LineItem("Bread", 1, 275))
    returned.clear()

    assert receipt.items == [LineItem("Apple", 1, 150)]


# --- Totals -----------------------------------------------------------------


def test_totals_without_discount() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Apple", 2, 150))
    receipt.add(LineItem("Bread", 1, 275))

    assert receipt.subtotal_cents == 575
    assert receipt.discount_cents == 0
    assert receipt.total_cents == 575
    assert isinstance(receipt.subtotal_cents, int)
    assert isinstance(receipt.discount_cents, int)
    assert isinstance(receipt.total_cents, int)


def test_totals_with_discount() -> None:
    receipt = Receipt(discount_percent=10)
    receipt.add(LineItem("Apple", 2, 150))
    receipt.add(LineItem("Bread", 1, 275))

    # 575 * 10% = 57.5 -> 58 (half up)
    assert receipt.subtotal_cents == 575
    assert receipt.discount_cents == 58
    assert receipt.total_cents == 517


def test_discount_is_rounded_half_up_not_bankers_rounding() -> None:
    receipt = Receipt(discount_percent=10)
    receipt.add(LineItem("Gum", 1, 105))

    # 105 * 10% = 10.5 -> 11 half up (round-half-even would give 10)
    assert receipt.discount_cents == 11
    assert receipt.total_cents == 94


def test_discount_rounds_fractional_cents() -> None:
    receipt = Receipt(discount_percent=25)
    receipt.add(LineItem("Book", 1, 1999))

    # 1999 * 25% = 499.75 -> 500
    assert receipt.discount_cents == 500
    assert receipt.total_cents == 1499


def test_hundred_percent_discount_makes_total_zero() -> None:
    receipt = Receipt(discount_percent=100)
    receipt.add(LineItem("Apple", 1, 250))

    assert receipt.discount_cents == 250
    assert receipt.total_cents == 0


def test_empty_receipt_totals_are_zero() -> None:
    receipt = Receipt(discount_percent=10)

    assert receipt.subtotal_cents == 0
    assert receipt.discount_cents == 0
    assert receipt.total_cents == 0


@pytest.mark.parametrize("discount_percent", [-1, 101, 12.5, "10", True, None])
def test_receipt_rejects_invalid_discount_percent(discount_percent: object) -> None:
    with pytest.raises(ValueError):
        Receipt(discount_percent=discount_percent)  # type: ignore[arg-type]


def test_receipt_default_discount_is_zero() -> None:
    assert Receipt().discount_percent == 0
    assert Receipt(discount_percent=10).discount_percent == 10


# --- Rendering --------------------------------------------------------------


def test_render_matches_expected_plain_text() -> None:
    receipt = Receipt(discount_percent=10)
    receipt.add(LineItem("Apple", 2, 150))
    receipt.add(LineItem("Bread", 1, 275))

    assert receipt.render() == (
        "2 x Apple                           3.00\n"
        "1 x Bread                           2.75\n"
        "Subtotal                            5.75\n"
        "Discount                            0.58\n"
        "Total                               5.17"
    )


def test_render_omits_discount_line_when_discount_is_zero() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Apple", 1, 100))

    rendered = receipt.render()
    lines = rendered.splitlines()

    assert "Discount" not in rendered
    assert lines[-2].startswith("Subtotal")
    assert lines[-1].startswith("Total")


def test_render_omits_discount_line_when_rounded_discount_is_zero() -> None:
    receipt = Receipt(discount_percent=10)
    receipt.add(LineItem("Gum", 1, 4))

    # 10% of 4 cents rounds to 0, so no Discount line.
    assert receipt.discount_cents == 0
    assert "Discount" not in receipt.render()


def test_render_empty_receipt_shows_zero_subtotal_and_total() -> None:
    assert Receipt().render() == (
        "Subtotal                            0.00\n"
        "Total                               0.00"
    )


def test_render_amounts_have_two_decimals_without_currency_or_thousands_separator() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Book", 1, 123450))

    assert "1234.50" in receipt.render()


@pytest.mark.parametrize("width", [20, 40, 41, 80])
def test_every_rendered_line_is_exactly_width(width: int) -> None:
    receipt = Receipt(discount_percent=10)
    receipt.add(LineItem("Apple", 2, 150))
    receipt.add(LineItem("A very long item name that will not fit", 1, 275))

    for line in receipt.render(width=width).splitlines():
        assert len(line) == width


def test_render_truncates_name_that_does_not_fit_and_ends_with_ellipsis() -> None:
    receipt = Receipt()
    receipt.add(LineItem("A very long item name", 1, 100))

    rendered_lines = receipt.render(width=20).splitlines()

    assert rendered_lines[0] == "1 x A very l... 1.00"
    assert len(rendered_lines[0]) == 20


def test_render_keeps_separator_between_name_and_amount_at_width() -> None:
    # Regression: these two items used to render the same first line,
    # "1 x ABCDEFGHIJK11.00", because the name met the amount with no
    # separator.
    first = Receipt()
    first.add(LineItem("ABCDEFGHIJK1", 1, 100))
    second = Receipt()
    second.add(LineItem("ABCDEFGHIJK", 1, 1100))

    first_line = first.render(width=20).splitlines()[0]
    second_line = second.render(width=20).splitlines()[0]

    assert first_line == "1 x ABCDEFGH... 1.00"
    assert second_line == "1 x ABCDEFG... 11.00"
    assert first_line != second_line


def test_render_does_not_truncate_name_that_fits() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Pear", 1, 100))

    rendered_lines = receipt.render(width=20).splitlines()

    assert rendered_lines[0] == "1 x Pear        1.00"
    assert "..." not in rendered_lines[0]


@pytest.mark.parametrize("width", [0, 1, 19, -40])
def test_render_rejects_width_below_20(width: int) -> None:
    with pytest.raises(ValueError):
        Receipt().render(width=width)


def test_render_allows_width_20() -> None:
    for line in Receipt().render(width=20).splitlines():
        assert len(line) == 20


def test_render_replaces_line_breaks_in_name_with_space() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Apple\nBread", 1, 100))

    rendered = receipt.render(width=20)

    assert rendered.splitlines()[0] == "1 x Apple Bread 1.00"
    assert len(rendered.splitlines()) == 3


@pytest.mark.parametrize("name", ["Apple\rBread", "Apple\r\nBread"])
def test_render_keeps_other_line_breaks_on_one_physical_line(name: str) -> None:
    receipt = Receipt()
    receipt.add(LineItem(name, 1, 100))

    lines = receipt.render(width=20).splitlines()

    assert len(lines) == 3
    assert all(len(line) == 20 for line in lines)
    assert lines[0].startswith("1 x Apple")


def test_render_fits_name_whose_trailing_space_is_the_separator() -> None:
    receipt = Receipt()
    receipt.add(LineItem("AB ", 10000, 1000))

    assert receipt.render(width=20).splitlines() == [
        "10000 x AB 100000.00",
        "Subtotal   100000.00",
        "Total      100000.00",
    ]


def test_render_raises_when_name_only_fits_by_meeting_the_amount() -> None:
    # Only one character is available for the name once the separator
    # space is reserved, and that cannot hold the ellipsis either.
    receipt = Receipt()
    receipt.add(LineItem("A:", 10000, 10000))

    with pytest.raises(ValueError):
        receipt.render(width=20)


def test_render_truncates_name_that_only_fits_without_separator() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Averylongnam", 1, 100))

    lines = receipt.render(width=20).splitlines()

    assert lines[0] == "1 x Averylon... 1.00"
    assert len(lines[0]) == 20


@pytest.mark.parametrize("name", ["A\u200cB", "A\u200dB"])
def test_render_preserves_joiner_characters_in_fitting_name(name: str) -> None:
    receipt = Receipt()
    receipt.add(LineItem(name, 1, 100))

    lines = receipt.render(width=20).splitlines()

    assert lines[0].startswith(f"1 x {name}")
    assert name in lines[0]
    assert all(len(line) == 20 for line in lines)


def test_render_truncates_padded_name_that_exceeds_available_space() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Apple          ", 1, 100))

    lines = receipt.render(width=20).splitlines()

    assert lines[0] == "1 x Apple   ... 1.00"
    assert len(lines[0]) == 20


@pytest.mark.parametrize(
    "name",
    ["A\tB", "A\x00B", "A\x07B", "A\x08B", "A\x1bB", "A\x7fB", "A\u200bB"],
)
def test_render_replaces_tabs_and_controls_in_name_with_space(name: str) -> None:
    receipt = Receipt()
    receipt.add(LineItem(name, 1, 100))

    lines = receipt.render(width=20).splitlines()

    assert len(lines) == 3
    assert all(len(line) == 20 for line in lines)
    assert lines[0] == "1 x A B         1.00"
    assert all(char.isprintable() or char == " " for line in lines for char in line)


def test_render_truncates_only_the_name_preserving_quantity() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Applesauce", 10000, 10000))

    rendered_lines = receipt.render(width=25).splitlines()

    assert rendered_lines[0] == "10000 x App... 1000000.00"
    assert len(rendered_lines[0]) == 25


def test_render_truncates_name_to_ellipsis_when_only_three_characters_remain() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Apples", 1000, 10000))

    lines = receipt.render(width=20).splitlines()

    assert lines == [
        "1000 x ... 100000.00",
        "Subtotal   100000.00",
        "Total      100000.00",
    ]
    assert all(len(line) == 20 for line in lines)


def test_render_raises_when_width_cannot_fit_quantity_name_and_amount() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Apple", 10000, 10000))

    with pytest.raises(ValueError):
        receipt.render(width=20)


def test_render_raises_when_width_cannot_fit_subtotal_label() -> None:
    # The amount alone leaves only 7 characters at width 20, so the
    # required "Subtotal" label cannot be shown intact. The one-letter
    # name fits its item line, so this isolates the label branch.
    receipt = Receipt()
    receipt.add(LineItem("A", 1, 12345678901))

    with pytest.raises(ValueError, match="label"):
        receipt.render(width=20)


def test_render_large_amount_at_sufficient_width_is_exactly_width() -> None:
    receipt = Receipt()
    receipt.add(LineItem("Apple", 1, 12345678901))

    lines = receipt.render(width=30).splitlines()

    assert lines[0] == "1 x Apple         123456789.01"
    assert all(len(line) == 30 for line in lines)
