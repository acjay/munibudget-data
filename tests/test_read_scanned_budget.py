"""Tests of scan_reader.py: clearing grid lines, laying out words, and finding text on the page."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import scan_reader as reader


def word(text: str, left: int, right: int, middle: float = 100) -> object:
    return reader.Word(text, left, right, middle, 30)


def test_grid_lines_are_cleared_and_letters_kept() -> None:
    page = np.full((400, 400), 255, dtype=np.uint8)
    page[200:203, :] = 0
    page[100:130, 50:60] = 0

    cleared = reader.without_grid_lines(page)

    assert cleared[201, 300] > reader.INK
    assert cleared[115, 55] == 0


def test_shading_is_cleared_and_letters_kept() -> None:
    page = np.full((60, 60), 190, dtype=np.uint8)
    page[20:40, 20:26] = 20

    # A speck of the kind that a scanner makes of grey.
    page[50, 50] = 40

    cleared = np.asarray(reader.without_shading(reader.Image.fromarray(page)))

    assert cleared[5, 5] == cleared[50, 50] == 255
    assert cleared[30, 23] == 0


def test_amounts_line_up_on_the_right() -> None:
    rows = reader.lay_out(
        [
            word('Police', 300, 400),
            word('1,000.00', 1900, 2080),
            word('Fire', 300, 360, 200),
            word('25.00', 1990, 2080, 200),
        ]
    )

    assert rows[0].text.startswith(' ' * 19 + 'Police')
    assert len(rows[0].text) == len(rows[1].text) == 130


@pytest.mark.parametrize(
    ('read', 'printed'),
    [
        ('1 728,653.00', '1,728,653.00'),
        ('2800.00', '2,800.00'),
        ('220,531 80', '220,531.80'),
        ('1,136,730,00', '1,136,730.00'),
        ('5,300.00.', '5,300.00'),
        ('“759,074.32', '759,074.32'),
        ('12, 345.67', '12,345.67'),
        ('20-1 30', '20-130'),
        ('1,234,567.89', '1,234,567.89'),
        ('(P.L. 1997, Chapters 162 & 167)', '(P.L. 1997, Chapters 162 & 167)'),
    ],
)
def test_broken_amounts_are_repaired(read: str, printed: str) -> None:
    assert reader.lay_out([word(read, 1600, 2080)])[0].text.strip() == printed


def page_with(words: list, angle: float, drawn_size: tuple[int, int], straight_size: tuple[int, int]) -> object:
    return reader.PageText(reader.lay_out(words), drawn_size, straight_size, angle)


def test_text_is_found_on_the_page() -> None:
    page = page_with([word('Police', 300, 400), word('1,000.00', 1900, 2080)], 0, (4000, 3000), (4000, 3000))
    start = page.text.index('1,000.00')

    assert page.box_of(0, start, start + 8) == pytest.approx((1900, 85, 2080, 115))
    assert page.box_of(0, start + 4, start + 8) == pytest.approx((1990, 85, 2080, 115))


def test_text_that_was_not_read_is_placed_by_its_column() -> None:
    page = page_with([word('Police', 300, 400)], 0, (4000, 3000), (4000, 3000))

    assert page.box_of(0, 100, 110) == pytest.approx((1600, 85, 1760, 115))


def test_text_is_found_on_a_sideways_page() -> None:
    # Turned a quarter counterclockwise, the right edge of the page as drawn becomes the top.
    page = page_with([word('Police', 300, 400)], 90, (3000, 4000), (4000, 3000))
    start = page.text.index('Police')

    assert page.box_of(0, start, start + 6) == pytest.approx((2885, 300, 2915, 400))
