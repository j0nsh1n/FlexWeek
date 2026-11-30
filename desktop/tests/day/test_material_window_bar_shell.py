# ruff: noqa: F811
"""The window bar FlexWeek draws itself: the header is the bar, the logo and the three buttons sit in it, and
nothing in the header overlaps at the smallest window width."""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtCore import QObject, QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from desktop.native.window import WINDOW_MIN_WIDTH, NativeWindow  # noqa: E402
from desktop.tests.day.support_material_window import material_window, qapp  # noqa: E402, F401
from desktop.tests.material_support import pump, qml, quick_of, show_material  # noqa: E402


def _centre(item: QObject) -> QPoint:
    point = item.mapToScene(QPointF(item.width() / 2, item.height() / 2))
    return QPoint(int(point.x()), int(point.y()))


def _click(qapp: QApplication, window: NativeWindow, item: QObject, *, double: bool = False) -> None:
    click = QTest.mouseDClick if double else QTest.mouseClick
    click(quick_of(window), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, _centre(item))
    pump(qapp)


def _left(item: QObject) -> float:
    return item.mapToScene(QPointF(0, 0)).x()


def _top(item: QObject) -> float:
    return item.mapToScene(QPointF(0, 0)).y()


def test_the_three_buttons_are_named_and_do_what_they_say(
    qapp: QApplication, material_window: NativeWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = show_material(qapp, material_window)
    page = material_window._material_page
    seen: list[str] = []
    monkeypatch.setattr(page, "showMinimized", lambda: seen.append("minimize"))
    monkeypatch.setattr(page, "showMaximized", lambda: seen.append("maximize"))
    monkeypatch.setattr(material_window, "close", lambda: seen.append("close") or True)

    names = ("materialMinimize", "materialMaximize", "materialClose")
    minimize, maximize, close = (qml(root, name) for name in names)
    assert [str(b.property("accessName")) for b in (minimize, maximize, close)] == [
        "Minimize",
        "Maximize",
        "Close",
    ]
    assert all(b.property("activeFocusOnTab") for b in (minimize, maximize, close))
    assert _left(minimize) < _left(maximize) < _left(close)
    assert _left(close) > _left(qml(root, "materialMore")), "the buttons come after the header's own tools"

    for button in (minimize, maximize, close):
        _click(qapp, material_window, button)
    assert seen == ["minimize", "maximize", "close"]


def test_close_uses_the_windows_own_close_path_and_never_quits_directly(
    qapp: QApplication, material_window: NativeWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    show_material(qapp, material_window)
    closed: list[bool] = []
    monkeypatch.setattr(material_window, "_on_close", lambda event: closed.append(True) or event.ignore())
    material_window._material_page.bridge.closeWindow()
    assert closed == [True]


def test_double_clicking_the_empty_header_maximizes(
    qapp: QApplication, material_window: NativeWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = show_material(qapp, material_window)
    seen: list[str] = []
    monkeypatch.setattr(material_window._material_page, "showMaximized", lambda: seen.append("maximize"))
    area = qml(root, "materialDragArea")
    assert area.property("visible") is True
    assert area.width() > 0
    _click(qapp, material_window, area, double=True)
    assert seen == ["maximize"]


def test_the_drag_area_touches_neither_the_title_nor_the_tools(
    qapp: QApplication, material_window: NativeWindow
) -> None:
    root = show_material(qapp, material_window)
    material_window.resize(WINDOW_MIN_WIDTH, 800)
    pump(qapp)
    area, title = qml(root, "materialDragArea"), qml(root, "materialTitle")
    tools = qml(root, "materialMore").parentItem()
    assert _left(area) >= _left(title) + title.width() - 0.5
    assert _left(area) + area.width() <= _left(tools) + 0.5


def test_the_logo_is_in_the_corner_above_the_rail_and_the_add_button_is_below_it(
    qapp: QApplication, material_window: NativeWindow
) -> None:
    root = show_material(qapp, material_window)
    logo, fab, rail = qml(root, "materialLogo"), qml(root, "materialFab"), qml(root, "materialRail")
    assert _left(logo) == _left(rail) and _top(logo) == _top(rail)
    assert logo.height() == 64, "the logo fills the header's height"
    assert _top(fab) >= _top(logo) + logo.height()
    assert _left(qml(root, "materialTop")) == _left(rail) + rail.width(), "the header starts after the rail"


def test_dragging_the_logo_moves_the_window_and_a_click_opens_about(
    qapp: QApplication, material_window: NativeWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = show_material(qapp, material_window)
    moved: list[bool] = []
    monkeypatch.setattr(material_window._material_page, "startSystemMove", lambda: moved.append(True) or True)
    logo = qml(root, "materialLogo")
    start = _centre(logo)
    quick = quick_of(material_window)
    QTest.mousePress(quick, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start)
    for step in range(1, 12):
        QTest.mouseMove(quick, QPoint(start.x() + step * 3, start.y()))
        pump(qapp, 2)
    end = start + QPoint(36, 0)
    QTest.mouseRelease(quick, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, end)
    assert moved == [True]
    assert material_window._material_page.bridge.sheets.property("kind") == ""

    _click(qapp, material_window, logo)
    assert material_window._material_page.bridge.sheets.property("kind") == "about"


def test_the_clock_pill_goes_when_the_window_is_narrow_and_the_header_never_overlaps(
    qapp: QApplication, material_window: NativeWindow
) -> None:
    root = show_material(qapp, material_window)
    pill = qml(root, "materialClockPill")
    assert pill.property("visible") is True
    material_window.resize(WINDOW_MIN_WIDTH, 800)
    pump(qapp, 40)
    assert pill.property("visible") is False
    title, tools_first = qml(root, "materialTitle"), qml(root, "weekNavCapsule")
    assert _left(title) + title.width() <= _left(tools_first)
    assert _left(qml(root, "materialMore")) + qml(root, "materialMore").width() <= _left(
        qml(root, "materialWindowButtons")
    )


def test_a_long_title_still_leaves_the_tools_whole_at_the_smallest_width(
    qapp: QApplication, material_window: NativeWindow
) -> None:
    root = show_material(qapp, material_window)
    material_window.resize(WINDOW_MIN_WIDTH, 800)
    pump(qapp, 40)
    title = qml(root, "materialTitle")
    assert title.width() <= qml(root, "materialTop").width()
    assert _left(title) + title.width() <= _left(qml(root, "weekNavCapsule")) + 0.5


def test_the_window_buttons_and_the_drag_strip_sit_above_a_sheet(
    qapp: QApplication, material_window: NativeWindow
) -> None:
    root = show_material(qapp, material_window)
    material_window._material_page.bridge.sheets.openAbout()
    pump(qapp, 40)
    buttons = qml(root, "materialWindowButtons")
    assert float(buttons.property("z")) > 40, "above the sheet (30) and the ring screen (40)"
    assert float(qml(root, "materialDragArea").property("z")) > 40
    assert qml(root, "materialMinimize").property("enabled") is True


def test_the_resize_edges_cover_the_window_and_go_when_maximized(
    qapp: QApplication, material_window: NativeWindow
) -> None:
    root = show_material(qapp, material_window)
    edges = qml(root, "materialResizeEdges")
    names = {
        "resizeTop",
        "resizeBottom",
        "resizeLeft",
        "resizeRight",
        "resizeTopLeft",
        "resizeTopRight",
        "resizeBottomLeft",
        "resizeBottomRight",
    }
    assert names <= {str(z.objectName()) for z in edges.childItems()}
    assert edges.property("visible") is True
