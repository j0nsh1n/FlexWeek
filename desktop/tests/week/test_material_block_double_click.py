"""A double-click on a fixed block opens its Edit sheet once and the sheet stays open (J40).

The first click opens the sheet at once, so the second click of the pair lands on the sheet's scrim; a block
that sits outside the 560 px card (Monday, on the left of Week and Day) would have its sheet closed again.
Expected values: the Edit fixed time sheet for Club, open after one click, after Enter, and after two.
"""

# ruff: noqa: F811  (pytest fixtures imported by name)
from __future__ import annotations

from datetime import timedelta

import pytest

pytest.importorskip("PySide6")

from PySide6.QtCore import QObject, QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from desktop.native.window import NativeWindow  # noqa: E402
from desktop.tests.light_app import window  # noqa: E402,F401
from desktop.tests.material_support import named, pump, qml, quick_of  # noqa: E402
from desktop.tests.sheets.support_material_sheets import (  # noqa: E402
    bridge,
    centre,
    find,
    material_week,
    week_monday,
)
from desktop.tests.waiting import wait_until  # noqa: E402
from desktop.tests.window_support import qapp, settled  # noqa: E402,F401

MONDAY = 0
NO_MODIFIER = Qt.KeyboardModifier.NoModifier
LEFT = Qt.MouseButton.LeftButton


def club_on_monday(qapp, window: NativeWindow, screen: str) -> QObject:
    """Material on Week or on Day (opened on Monday) with Club at 17:30 on Monday, and its block."""
    root = material_week(qapp, window)
    window.session.add_block(
        {
            "id": "club",
            "title": "Club",
            "kind": "locked",
            "category": "extra",
            "start": "17:30",
            "duration_min": 60,
            "days": [MONDAY],
        }
    )
    window.session.save()
    settled(qapp, window)
    pump(qapp)
    if screen == "day":
        window.session.open_day((week_monday(window) + timedelta(days=MONDAY)).isoformat())
        bridge(window).showPage("day")
        pump(qapp)
        scope = qml(root, "materialDay")
        wait_until(
            qapp,
            lambda: any(
                any(str(label.property("text")) == "Club" for label in named(block, "title"))
                for block in named(scope, "weekBlock")
            ),
        )
    else:
        scope = root
    block = next(
        b
        for b in named(scope, "weekBlock")
        if any(str(t.property("text")) == "Club" for t in named(b, "title"))
    )
    # Focus scrolls the block into view, as the student's own scrolling would.
    block.forceActiveFocus()
    pump(qapp)
    return block


def left_edge(block: QObject) -> QPoint:
    """Eight pixels inside the block's left edge, halfway down: as far from the middle sheet as it gets."""
    spot = block.mapToScene(QPointF(8, block.height() / 2))
    return QPoint(int(spot.x()), int(spot.y()))


def outside_the_card(root: QObject, point: QPoint) -> bool:
    card = find(root, "sheetCard")
    top_left = card.mapToScene(QPointF(0, 0))
    return not (
        top_left.x() <= point.x() < top_left.x() + card.width()
        and top_left.y() <= point.y() < top_left.y() + card.height()
    )


@pytest.mark.parametrize("screen", ["week", "day"])
def test_a_double_click_on_a_block_opens_its_edit_sheet_once_and_it_stays_open(
    qapp, window: NativeWindow, screen: str
) -> None:
    block = club_on_monday(qapp, window, screen)
    point = left_edge(block)
    sheets = bridge(window).sheets
    opened = []
    sheets.changed.connect(lambda: opened.append(str(sheets.kind)))
    QTest.mouseDClick(quick_of(window), LEFT, NO_MODIFIER, point)
    pump(qapp, 40)
    assert sheets.kind == "block"
    assert sheets.form["heading"] == "Edit fixed time"
    assert sheets.form["title"] == "Club"
    assert outside_the_card(window._material_page.root, point), "the second click must land on the scrim"
    assert opened.count("block") >= 1 and opened[-1] == "block", "the sheet opened and was not closed again"
    assert "" not in opened, "the sheet was never closed in between"
    sheets.forceClose()
    pump(qapp)


@pytest.mark.parametrize("screen", ["week", "day"])
def test_a_single_click_and_enter_still_open_the_edit_sheet(qapp, window: NativeWindow, screen: str) -> None:
    block = club_on_monday(qapp, window, screen)
    sheets = bridge(window).sheets
    QTest.mouseClick(quick_of(window), LEFT, NO_MODIFIER, centre(block))
    wait_until(qapp, lambda: sheets.kind == "block")
    assert sheets.form["heading"] == "Edit fixed time"
    sheets.forceClose()
    pump(qapp)
    assert sheets.kind == ""

    block.forceActiveFocus()
    pump(qapp)
    QTest.keyClick(quick_of(window), Qt.Key.Key_Return)
    wait_until(qapp, lambda: sheets.kind == "block")
    assert sheets.form["title"] == "Club"
    sheets.forceClose()
    pump(qapp)
