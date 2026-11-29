# ruff: noqa: F811
"""Picking a row from an open dropdown list or More menu takes the click exclusively: nothing
underneath (Back in the Add fixed time wizard, a Days chip in the alarm form, or a card/block
behind the More menu) reacts, and Enter on a highlighted list item picks only that item.
"""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtCore import QObject, QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from desktop.native.calendar import sunday_due  # noqa: E402
from desktop.native.window import NativeWindow  # noqa: E402
from desktop.tests.material_support import (  # noqa: E402
    focus_quick,
    named,
    pump,
    quick_of,
    quick_window_of,
    visuals,
)
from desktop.tests.sheets.support_material_sheet_fixtures import (  # noqa: E402,F401
    find_named,
    open_light,
    qapp,
    settle,
    sheets,
    shell,
)
from desktop.tests.sheets.support_material_sheets import block_named, centre  # noqa: E402
from desktop.tests.waiting import wait_until  # noqa: E402

ROW = 44


def _scene(shell: NativeWindow) -> QObject:
    return quick_window_of(shell).contentItem()


def _is_shown(item: QObject) -> bool:
    """Whether the item and every ancestor up to the scene is visible."""
    while item is not None:
        if not item.isVisible():
            return False
        item = item.parentItem()
    return True


def _open_picker(shell: NativeWindow) -> QObject:
    lists = [
        item for item in visuals(_scene(shell)) if str(item.objectName()) == "pickerList" and _is_shown(item)
    ]
    assert lists, "no open pickerList found"
    return lists[-1]


def _tap(shell: NativeWindow, spot: QPoint) -> None:
    """A real left click through the Quick window, with pointer arrival as on screen."""
    quick = quick_of(shell)
    app = QApplication.instance()
    QTest.mouseMove(quick, spot)
    pump(app, 5)
    QTest.mousePress(quick, Qt.MouseButton.LeftButton, pos=spot)
    pump(app, 5)
    QTest.mouseRelease(quick, Qt.MouseButton.LeftButton, pos=spot)
    pump(app, 20)


def _scene_rect(item: QObject) -> tuple[float, float, float, float]:
    bounds = item.boundingRect()
    top_left = item.mapToScene(bounds.topLeft())
    bottom_right = item.mapToScene(bounds.bottomRight())
    return (
        float(top_left.x()),
        float(top_left.y()),
        float(bottom_right.x()),
        float(bottom_right.y()),
    )


def _row_scene_rect(picker: QObject, index: int) -> tuple[float, float, float, float]:
    row_top = index * ROW - float(picker.property("contentY"))
    row_bottom = row_top + ROW
    height = float(picker.property("height"))
    clipped_top = max(0.0, row_top)
    clipped_bottom = min(height, row_bottom)
    top_left = picker.mapToScene(QPointF(0.0, clipped_top))
    bottom_right = picker.mapToScene(QPointF(float(picker.property("width")), clipped_bottom))
    return (
        float(top_left.x()),
        float(top_left.y()),
        float(bottom_right.x()),
        float(bottom_right.y()),
    )


def _overlap_centre(
    rect_a: tuple[float, float, float, float], rect_b: tuple[float, float, float, float]
) -> QPoint | None:
    x0, y0 = max(rect_a[0], rect_b[0]), max(rect_a[1], rect_b[1])
    x1, y1 = min(rect_a[2], rect_b[2]), min(rect_a[3], rect_b[3])
    if x1 - x0 < 8 or y1 - y0 < 8:
        return None
    return QPoint(int((x0 + x1) / 2), int((y0 + y1) / 2))


def _overlapping_row_click(
    picker: QObject,
    options: list[dict],
    current_value: object,
    underneath: list[QObject],
) -> tuple[int, object, QPoint, QObject]:
    """Find a visible non-current picker row that sits over one of `underneath` and return its
    row index, option value, the click point inside both items, and the overlapped item."""
    view_top = float(picker.property("contentY"))
    view_bottom = view_top + float(picker.property("height"))
    for index, option in enumerate(options):
        if option["value"] == current_value:
            continue
        row_top = index * ROW
        row_bottom = row_top + ROW
        # Only a row wholly in view: a sliver at the list's edge is too easy to miss.
        if row_top < view_top or row_bottom > view_bottom:
            continue
        row_rect = _row_scene_rect(picker, index)
        for target in underneath:
            spot = _overlap_centre(row_rect, _scene_rect(target))
            if spot is not None:
                return index, option["value"], spot, target
    raise AssertionError("no visible non-current picker row overlaps the target underneath")


def _open_field_list(qapp: QApplication, shell: NativeWindow, field_name: str) -> QObject:
    shell.activateWindow()
    focus_quick(shell)
    root = quick_of(shell).rootObject()
    field = find_named(root, field_name)
    field.forceActiveFocus()
    pump(qapp)
    QTest.keyClick(quick_of(shell), Qt.Key.Key_Space)
    pump(qapp, 10)
    picker = _open_picker(shell)
    _wait_until_settled(qapp, picker)
    return picker


def _wait_until_settled(qapp: QApplication, picker: QObject) -> None:
    """The list places itself on the chosen row twice while it opens: once before it knows its height
    (which can leave it scrolled past its end) and again once it is open. Rows are measured only once it sits
    where that second placement puts it (PickerField.centreChosen)."""
    seen: list[float] = []

    def placed() -> bool:
        height = float(picker.property("height"))
        end = max(0.0, float(picker.property("contentHeight")) - height)
        wanted = int(picker.property("currentIndex")) * ROW - (height - ROW) / 2
        offset = float(picker.property("contentY"))
        seen.append(offset)
        return height > 0 and abs(offset - max(0.0, min(end, wanted))) < 0.5

    wait_until(qapp, placed, what=lambda: f"the open list never sat on its chosen row: contentY {seen[-3:]}")


def test_picking_start_time_over_back_does_not_step_wizard_back(
    qapp: QApplication, shell: NativeWindow, sheets
) -> None:
    shell.resize(1280, 960)
    pump(qapp, 30)
    sheets.openBlock()
    sheets.setText("title", "Chess club")
    sheets.next()
    sheets.setText("start", "16:00")
    pump(qapp, 40)
    assert sheets.form["step"] == 1

    root = quick_of(shell).rootObject()
    back_button = find_named(root, "blockBack")
    picker = _open_field_list(qapp, shell, "blockStart")

    _index, wanted, spot, _target = _overlapping_row_click(
        picker, list(sheets.form["startOptions"]), sheets.form["start"], [back_button]
    )
    _tap(shell, spot)

    assert sheets.form["start"] == wanted
    assert sheets.form["step"] == 1, "picking a start time must not also press Back underneath"
    assert sheets.kind == "block"
    wait_until(qapp, lambda: not _is_shown(picker), what="start-time list to close")
    sheets.forceClose()
    pump(qapp, 5)


def test_picking_category_over_back_does_not_step_wizard_back(
    qapp: QApplication, shell: NativeWindow, sheets
) -> None:
    shell.resize(1280, 960)
    pump(qapp, 30)
    sheets.openBlock()
    sheets.setText("title", "Chess club")
    sheets.next()
    if not any(day["on"] for day in sheets.form["days"]):
        sheets.toggleDay(5)
    sheets.next()
    categories = list(sheets.form["categoryOptions"])
    sheets.setText("category", categories[-1]["value"])
    pump(qapp, 40)
    assert sheets.form["step"] == 2

    root = quick_of(shell).rootObject()
    back_button = find_named(root, "blockBack")
    picker = _open_field_list(qapp, shell, "blockCategory")

    _index, wanted, spot, _target = _overlapping_row_click(
        picker, categories, sheets.form["category"], [back_button]
    )
    _tap(shell, spot)

    assert sheets.form["category"] == wanted
    assert sheets.form["step"] == 2, "picking a category must not also press Back underneath"
    assert sheets.kind == "block"
    wait_until(qapp, lambda: not _is_shown(picker), what="category list to close")
    sheets.forceClose()
    pump(qapp, 5)


def test_picking_alarm_hour_over_days_chips_does_not_toggle_a_day(
    qapp: QApplication, shell: NativeWindow, sheets
) -> None:
    shell.resize(1280, 960)
    pump(qapp, 30)
    sheets.openAlarm("")
    sheets.setAlarmNumber("hour", 12)
    pump(qapp, 40)
    assert sheets.kind == "alarm"
    days_before = [day["on"] for day in sheets.form["days"]]

    root = quick_of(shell).rootObject()
    day_chips = [find_named(root, f"alarmDay{i}") for i in range(len(days_before))]
    picker = _open_field_list(qapp, shell, "alarmHour")

    _index, wanted, spot, _chip = _overlapping_row_click(
        picker, list(sheets.form["hours"]), sheets.form["hour"], day_chips
    )
    _tap(shell, spot)

    assert sheets.form["hour"] == wanted
    assert [day["on"] for day in sheets.form["days"]] == days_before, (
        "picking an alarm hour must not toggle the Days chip underneath"
    )
    assert sheets.kind == "alarm"
    wait_until(qapp, lambda: not _is_shown(picker), what="alarm hour list to close")
    sheets.forceClose()
    pump(qapp, 5)


def test_enter_on_highlighted_list_item_picks_it_without_triggering_controls_underneath(
    qapp: QApplication, shell: NativeWindow, sheets
) -> None:
    shell.resize(1280, 960)
    pump(qapp, 30)

    # Add fixed time wizard: Enter on Start picks the highlighted time and stays on step 1.
    sheets.openBlock()
    sheets.setText("title", "Chess club")
    sheets.next()
    sheets.setText("start", "16:00")
    pump(qapp, 40)
    start_options = list(sheets.form["startOptions"])
    before_index = next(i for i, opt in enumerate(start_options) if opt["value"] == "16:00")
    expected_start = start_options[before_index + 1]["value"]

    picker = _open_field_list(qapp, shell, "blockStart")
    assert int(picker.property("currentIndex")) == before_index
    QTest.keyClick(quick_of(shell), Qt.Key.Key_Down)
    pump(qapp, 10)
    assert int(picker.property("currentIndex")) == before_index + 1
    QTest.keyClick(quick_of(shell), Qt.Key.Key_Return)
    pump(qapp, 20)

    assert sheets.form["start"] == expected_start
    assert sheets.form["step"] == 1
    assert sheets.kind == "block"
    wait_until(qapp, lambda: not _is_shown(picker), what="start-time list to close on Enter")
    sheets.forceClose()
    pump(qapp, 5)

    # Alarm form: Enter on Hour picks the highlighted hour without saving or toggling Days.
    sheets.openAlarm("")
    sheets.setAlarmNumber("hour", 12)
    pump(qapp, 40)
    days_before = [day["on"] for day in sheets.form["days"]]

    alarm_picker = _open_field_list(qapp, shell, "alarmHour")
    assert int(alarm_picker.property("currentIndex")) == 12
    QTest.keyClick(quick_of(shell), Qt.Key.Key_Down)
    pump(qapp, 10)
    assert int(alarm_picker.property("currentIndex")) == 13
    QTest.keyClick(quick_of(shell), Qt.Key.Key_Return)
    pump(qapp, 20)

    assert sheets.form["hour"] == 13
    assert [day["on"] for day in sheets.form["days"]] == days_before
    assert sheets.kind == "alarm"
    wait_until(qapp, lambda: not _is_shown(alarm_picker), what="alarm hour list to close on Enter")
    sheets.forceClose()
    pump(qapp, 5)


def test_more_menu_clicks_do_not_click_through_to_cards_or_blocks(
    qapp: QApplication, shell: NativeWindow, sheets
) -> None:
    shell.resize(1280, 960)
    due = sunday_due(shell.session.week_start)
    for idx, title in enumerate(("Science poster", "Math worksheet", "Lab notes", "Reading log")):
        shell.session.add_homework(
            {"id": f"more-ct-{idx}", "title": title, "due": due, "estimate_min": 30, "revision": 0}
        )
    shell.session.save()
    settle(qapp, shell)
    shell._material_page.publish()
    pump(qapp, 30)

    root = quick_of(shell).rootObject()
    cards = named(root, "homeworkCard")
    assert len(cards) >= 4

    # Clicking Copy day over a drawer card runs Copy day without opening Edit homework for the card.
    sheets.openMore()
    pump(qapp, 30)
    copy_row = find_named(root, "more_copyDay")
    copy_rect = _scene_rect(copy_row)
    overlap = next(
        (spot for card in cards if (spot := _overlap_centre(copy_rect, _scene_rect(card))) is not None),
        None,
    )
    assert overlap is not None, "Copy day in MoreMenu must sit over a drawer card to test click-through"
    _tap(shell, overlap)

    assert shell.session.clipboard is not None and shell.session.clipboard["kind"] == "day"
    assert sheets.moreOpen is False
    assert sheets.kind == "", "clicking a MoreMenu row must not also open the card underneath"

    # Clicking outside MoreMenu over a block only closes MoreMenu and does not open the block.
    sheets.openMore()
    pump(qapp, 30)
    essay = block_named(root, "History essay")
    menu_rect = _scene_rect(find_named(root, "materialMoreMenu"))
    essay_spot = centre(essay)
    assert not (
        menu_rect[0] <= essay_spot.x() <= menu_rect[2] and menu_rect[1] <= essay_spot.y() <= menu_rect[3]
    ), "History essay must lie outside MoreMenu to test backdrop dismissal"
    _tap(shell, essay_spot)

    assert sheets.moreOpen is False
    assert sheets.kind == "", "clicking outside MoreMenu must not also open the block underneath"
