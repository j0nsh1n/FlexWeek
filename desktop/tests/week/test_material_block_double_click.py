"""A double-click on a fixed block opens its Edit sheet once and the sheet stays open (J40).

The first click opens the sheet at once, so the second click of the pair lands on whatever the sheet put under
that spot. On a block outside the 560 px card (Monday, on the left of Week and Day) that is the scrim, which
closed the sheet again. On a block under the card (Wednesday to Saturday on Week, most of Day at 1280x800) it
is one of the sheet's own controls: Cancel closed it, Delete asked "Delete fixed time", and so on.
Expected values: the Edit fixed time sheet for Club, open after one click, after Enter, and after two, with
nothing the sheet shows pressed by the second click; a later click on the same control still works.
"""

# ruff: noqa: F811  (pytest fixtures imported by name)
from __future__ import annotations

from datetime import timedelta

import pytest

pytest.importorskip("PySide6")

from PySide6.QtCore import QObject, QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402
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


def club_blocks(
    qapp, window: NativeWindow, screen: str, days: list[int], start: str = "17:30", minutes: int = 60
) -> tuple[QObject, list[QObject]]:
    """Material on Week or on Day (opened on Monday) with Club on the given days, and its blocks."""
    root = material_week(qapp, window)
    window.session.add_block(
        {
            "id": "club",
            "title": "Club",
            "kind": "locked",
            "category": "extra",
            "start": start,
            "duration_min": minutes,
            "days": days,
        }
    )
    window.session.save()
    settled(qapp, window)
    pump(qapp)
    if screen == "day":
        # Day from the rail opens on today, so Monday is picked after it is showing.
        bridge(window).showPage("day")
        settled(qapp, window)
        pump(qapp)
        window.session.open_day((week_monday(window) + timedelta(days=MONDAY)).isoformat())
        settled(qapp, window)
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
    blocks = [
        b
        for b in named(scope, "weekBlock")
        if any(str(t.property("text")) == "Club" for t in named(b, "title"))
    ]
    assert len(blocks) == len(days), f"{len(blocks)} Club blocks for {days}"
    return scope, blocks


def club_on_monday(qapp, window: NativeWindow, screen: str) -> QObject:
    """Club at 17:30 on Monday, brought into view as the student's own scrolling would."""
    _scope, blocks = club_blocks(qapp, window, screen, [MONDAY])
    blocks[0].forceActiveFocus()
    pump(qapp)
    return blocks[0]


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


CONTROLS = ["blockCancel", "deleteBlock"]


def under_a_control(qapp, window: NativeWindow, screen: str, control: str) -> tuple[QObject, QPoint]:
    """A Club block, scrolled so that the Edit sheet's control (Cancel or Delete) will sit under the middle of
    it, and that spot. Week has Club on Wednesday, Friday and Saturday, so one of them lies under the control;
    Day has Club on Monday, a block as wide as the card."""
    days = [2, 4, 5] if screen == "week" else [MONDAY]
    _scope, blocks = club_blocks(qapp, window, screen, days, start="15:00", minutes=120)
    root = window._material_page.root
    sheets = bridge(window).sheets
    # The sheet is the same for every day, so it is opened once only to learn where its control sits.
    sheets.editBlock("club", days[0])
    wait_until(qapp, lambda: sheets.kind == "block")
    pump(qapp, 40)
    spot = centre(find(root, control))
    sheets.forceClose()
    pump(qapp)
    assert sheets.kind == ""

    def holds(block: QObject) -> bool:
        local = block.mapFromScene(QPointF(spot))
        return 0 <= local.x() < block.width()

    lying_under = [b for b in blocks if holds(b)]
    assert lying_under, f"no Club block is as wide as the {control} button's place at {spot}"
    block = lying_under[0]
    scroller = qml(root, "weekScroller" if screen == "week" else "dayScroller")
    middle = block.mapToScene(QPointF(0, block.height() / 2)).y()
    scroller.setProperty("contentY", float(scroller.property("contentY")) + middle - spot.y())
    pump(qapp)
    local = block.mapFromScene(QPointF(spot))
    assert 0 <= local.x() < block.width() and 0 <= local.y() < block.height(), (
        f"the block does not cover the {control} button's place at {spot}"
    )
    return block, spot


@pytest.mark.parametrize("control", CONTROLS)
@pytest.mark.parametrize("screen", ["week", "day"])
def test_the_second_click_of_a_double_click_presses_nothing_the_sheet_shows(
    qapp, window: NativeWindow, screen: str, control: str
) -> None:
    _block, spot = under_a_control(qapp, window, screen, control)
    sheets = bridge(window).sheets
    opened = []
    sheets.changed.connect(lambda: opened.append(str(sheets.kind)))
    QTest.mouseDClick(quick_of(window), LEFT, NO_MODIFIER, spot)
    pump(qapp, 40)
    assert sheets.kind == "block", f"the second click reached {control}"
    assert sheets.form["heading"] == "Edit fixed time"
    assert sheets.ask == {}, f"the second click reached {control}"
    assert opened and opened[-1] == "block" and "" not in opened
    sheets.forceClose()
    pump(qapp)


@pytest.mark.parametrize("screen", ["week", "day"])
def test_a_click_elsewhere_right_after_the_first_still_reaches_the_sheet(
    qapp, window: NativeWindow, screen: str
) -> None:
    block, spot = under_a_control(qapp, window, screen, "blockCancel")
    sheets = bridge(window).sheets
    away = QPoint(spot.x(), spot.y() - 40)
    local = block.mapFromScene(QPointF(away))
    assert 0 <= local.y() < block.height(), "the first click must land on the block"
    QTest.mouseClick(quick_of(window), LEFT, NO_MODIFIER, away)
    wait_until(qapp, lambda: sheets.kind == "block")
    QTest.mouseClick(quick_of(window), LEFT, NO_MODIFIER, spot)
    wait_until(qapp, lambda: sheets.kind == "")


@pytest.mark.parametrize("screen", ["week", "day"])
def test_a_sheet_closed_at_once_lets_the_same_spot_open_the_block_again(
    qapp, window: NativeWindow, screen: str
) -> None:
    block = club_on_monday(qapp, window, screen)
    spot = centre(block)
    sheets = bridge(window).sheets
    QTest.mouseClick(quick_of(window), LEFT, NO_MODIFIER, spot)
    wait_until(qapp, lambda: sheets.kind == "block")
    # Closed straight away, well inside the double-click interval: nothing is left to guard.
    sheets.forceClose()
    pump(qapp, 1)
    assert sheets.kind == ""
    QTest.mouseClick(quick_of(window), LEFT, NO_MODIFIER, spot)
    wait_until(qapp, lambda: sheets.kind == "block")
    sheets.forceClose()
    pump(qapp)


def double_click_interval() -> int:
    return QGuiApplication.styleHints().mouseDoubleClickInterval()


def test_a_sheet_closed_and_another_opened_inside_the_interval_is_not_held(
    qapp, window: NativeWindow
) -> None:
    """Click block A, Esc, then open block B at once from elsewhere: a press at A's spot is a normal click on
    B's sheet, because the hold ended when A's sheet closed."""
    _block, spot = under_a_control(qapp, window, "week", "blockCancel")
    sheets = bridge(window).sheets
    QTest.mouseClick(quick_of(window), LEFT, NO_MODIFIER, spot)
    wait_until(qapp, lambda: sheets.kind == "block")
    QTest.keyClick(quick_of(window), Qt.Key.Key_Escape)
    wait_until(qapp, lambda: sheets.kind == "")
    sheets.editBlock("club", 4)
    wait_until(qapp, lambda: sheets.kind == "block")
    pump(qapp, 40)
    QTest.mouseClick(quick_of(window), LEFT, NO_MODIFIER, spot)
    wait_until(qapp, lambda: sheets.kind == "", what="Cancel on the second sheet did not respond")


def test_rows_rebuilt_while_the_sheet_is_open_leave_no_dead_spot(qapp, window: NativeWindow) -> None:
    """Rebuilding the blocks (a save, a sync) destroys the block that was clicked; its spot must open the
    block again once the interval is over."""
    _block, spot = under_a_control(qapp, window, "week", "blockCancel")
    sheets = bridge(window).sheets
    QTest.mouseClick(quick_of(window), LEFT, NO_MODIFIER, spot)
    wait_until(qapp, lambda: sheets.kind == "block")
    window.session.add_block(
        {
            "id": "other",
            "title": "Other",
            "kind": "locked",
            "category": "extra",
            "start": "08:00",
            "duration_min": 60,
            "days": [1],
        }
    )
    window.session.save()
    settled(qapp, window)
    pump(qapp, 40)
    sheets.forceClose()
    pump(qapp)
    assert sheets.kind == ""
    QTest.qWait(double_click_interval() + 150)
    QTest.mouseClick(quick_of(window), LEFT, NO_MODIFIER, spot)
    wait_until(qapp, lambda: sheets.kind == "block", what="the press at the old spot did not reach the block")
    sheets.forceClose()
    pump(qapp)


def test_a_second_press_off_on_both_axes_inside_qts_square_is_still_stopped(
    qapp, window: NativeWindow
) -> None:
    """Qt's double-click check is per axis, so a press that is `reach - 1` off in x and in y still counts."""
    _block, spot = under_a_control(qapp, window, "week", "blockCancel")
    sheets = bridge(window).sheets
    reach = QGuiApplication.styleHints().mouseDoubleClickDistance()
    # The old circle also stopped presses 1-2 px off on both axes; from 4 px only the square does.
    assert reach >= 4
    QTest.mouseClick(quick_of(window), LEFT, NO_MODIFIER, spot)
    wait_until(qapp, lambda: sheets.kind == "block")
    QTest.mouseClick(quick_of(window), LEFT, NO_MODIFIER, QPoint(spot.x() + reach - 1, spot.y() + reach - 1))
    pump(qapp, 40)
    assert sheets.kind == "block", "a press inside the square reached Cancel"
    sheets.forceClose()
    pump(qapp)
