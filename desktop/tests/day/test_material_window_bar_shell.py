# ruff: noqa: F811
"""The window bar FlexWeek draws itself: the header is the bar, the logo and the three buttons sit in it, and
nothing in the header overlaps at the smallest window width."""

from __future__ import annotations

import json
import os
from dataclasses import replace
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtCore import QObject, QPoint, QPointF, QRectF, Qt  # noqa: E402
from PySide6.QtGui import QWindow  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from desktop.native.window import WINDOW_MIN_WIDTH, NativeWindow  # noqa: E402
from desktop.tests.day.support_material_window import material_window, qapp  # noqa: E402, F401
from desktop.tests.light_app import _close, account, open_light_window  # noqa: E402
from desktop.tests.material_support import pump, qml, quick_of, show_material  # noqa: E402
from desktop.tests.window_support import look_file  # noqa: E402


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


def _rect(item: QObject) -> QRectF:
    return QRectF(_left(item), _top(item), item.width(), item.height())


def _overlap(a: QRectF, b: QRectF) -> bool:
    """True when the two rectangles share area (touching edges do not count)."""
    return a.intersected(b).width() > 0.5 and a.intersected(b).height() > 0.5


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
    # Pointer only, as on a system title bar: Tab must stay inside open prompts (test_material_settings_prompts).
    assert not any(b.property("activeFocusOnTab") for b in (minimize, maximize, close))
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
    title.setProperty("text", "A very long week title that cannot possibly fit beside the tools " * 3)
    pump(qapp, 40)
    assert title.property("implicitWidth") > qml(root, "materialTop").width()
    assert title.width() <= qml(root, "materialTop").width()
    assert _left(title) + title.width() <= _left(qml(root, "weekNavCapsule")) + 0.5


def test_the_window_buttons_and_the_drag_strip_work_above_a_sheet(
    qapp: QApplication, material_window: NativeWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = show_material(qapp, material_window)
    page = material_window._material_page
    page.bridge.sheets.openAbout()
    pump(qapp, 40)
    assert page.bridge.sheets.property("kind") == "about"
    seen: list[str] = []
    monkeypatch.setattr(page, "showMinimized", lambda: seen.append("minimize"))
    monkeypatch.setattr(page, "showMaximized", lambda: seen.append("maximize"))
    _click(qapp, material_window, qml(root, "materialMinimize"))
    assert seen == ["minimize"], "the sheet's scrim must not take the press"
    _click(qapp, material_window, qml(root, "materialDragArea"), double=True)
    assert seen == ["minimize", "maximize"]


_EDGE_NAMES = {
    "resizeTop",
    "resizeBottom",
    "resizeLeft",
    "resizeRight",
    "resizeTopLeft",
    "resizeTopRight",
    "resizeBottomLeft",
    "resizeBottomRight",
}


def test_the_resize_edges_are_there_and_a_drag_asks_the_system_to_resize_from_that_edge(
    qapp: QApplication, material_window: NativeWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = show_material(qapp, material_window)
    edges = qml(root, "materialResizeEdges")
    assert {str(z.objectName()) for z in edges.childItems()} >= _EDGE_NAMES
    assert edges.property("visible") is True
    page = material_window._material_page
    asked: list[Qt.Edge] = []
    monkeypatch.setattr(page, "startSystemResize", lambda edge: asked.append(edge) or True)
    quick = quick_of(material_window)
    for name, wanted, inward in (
        ("resizeRight", Qt.Edge.RightEdge, QPoint(-2, 0)),
        ("resizeTopLeft", Qt.Edge.TopEdge | Qt.Edge.LeftEdge, QPoint(2, 2)),
        ("resizeBottomRight", Qt.Edge.BottomEdge | Qt.Edge.RightEdge, QPoint(-2, -2)),
    ):
        asked.clear()
        start = _centre(qml(root, name))
        QTest.mousePress(quick, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start)
        for step in range(1, 12):
            QTest.mouseMove(quick, start + inward * step)
            pump(qapp, 2)
        QTest.mouseRelease(
            quick, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start + inward * 12
        )
        pump(qapp, 2)
        assert asked == [wanted], name


def test_the_resize_edges_stay_off_the_week_grid_and_drawer_sides(
    qapp: QApplication, material_window: NativeWindow
) -> None:
    root = show_material(qapp, material_window)
    width = quick_of(material_window).width()
    zone = qml(root, "resizeRight")
    for name in ("weekCalendarCard", "homeworkDrawer"):
        item = qml(root, name)
        assert _left(item) + item.width() <= width - zone.width(), f"{name} must clear the right zone"


def _controls_under(item: QObject) -> list[QObject]:
    """Every visible item below `item` that takes focus: what a press could land on."""
    found: list[QObject] = []
    for child in item.childItems():
        if child.isVisible() and child.width() > 0 and child.height() > 0:
            if child.property("activeFocusOnTab"):
                found.append(child)
            found.extend(_controls_under(child))
    return found


def test_no_edge_zone_touches_a_page_control_on_any_screen(
    qapp: QApplication, material_window: NativeWindow
) -> None:
    root = show_material(qapp, material_window)
    bridge = material_window._material_page.bridge
    straight = [qml(root, n) for n in ("resizeBottom", "resizeRight", "resizeLeft")]
    zones = straight + [qml(root, n) for n in ("resizeBottomLeft", "resizeBottomRight")]
    stage = qml(root, "materialStage")
    for screen in ("day", "week", "month", "myday", "settings"):
        bridge.showPage(screen)
        pump(qapp, 40)
        controls = _controls_under(stage)
        assert controls, f"{screen} has controls to check"
        if screen == "week":
            controls += [qml(root, "weekCalendarCard"), qml(root, "homeworkDrawer")]
        for zone in straight:
            assert not _overlap(_rect(zone), _rect(stage)), f"{zone.objectName()} covers the {screen} page"
        for control in controls:
            for zone in zones:
                assert not _overlap(_rect(zone), _rect(control)), (
                    f"{zone.objectName()} covers {control.objectName() or control} on {screen}"
                )


def test_the_bottom_corners_are_full_grips_and_the_sides_run_down_to_them(
    qapp: QApplication, material_window: NativeWindow
) -> None:
    root = show_material(qapp, material_window)
    for name in ("resizeBottomLeft", "resizeBottomRight"):
        zone = qml(root, name)
        assert (zone.width(), zone.height()) == (10, 10), name
    height = quick_of(material_window).height()
    for name in ("resizeLeft", "resizeRight"):
        side = qml(root, name)
        assert _top(side) + side.height() == height - 10, f"{name} meets the corner with no gap"
    bottom = qml(root, "resizeBottom")
    assert bottom.height() == 5 and _top(bottom) + bottom.height() == height


def test_a_maximized_window_loses_its_edges_and_outline_and_restores_from_the_button_and_the_strip(
    qapp: QApplication, material_window: NativeWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = show_material(qapp, material_window)
    page = material_window._material_page
    page.showMaximized()
    pump(qapp, 40)
    assert page.visibility() == QWindow.Visibility.Maximized
    assert qml(root, "materialResizeEdges").property("visible") is False
    assert qml(root, "materialFrameOutline").property("visible") is False
    middle = qml(root, "materialMaximize")
    assert str(middle.property("accessName")) == "Restore"
    assert str(middle.property("icon")) == "filter_none"

    seen: list[str] = []
    monkeypatch.setattr(page, "showNormal", lambda: seen.append("normal"))
    _click(qapp, material_window, middle)
    assert seen == ["normal"]
    _click(qapp, material_window, qml(root, "materialDragArea"), double=True)
    assert seen == ["normal", "normal"], "a double click on the strip restores a maximized window"
    monkeypatch.undo()
    page.showNormal()
    pump(qapp, 40)
    assert qml(root, "materialResizeEdges").property("visible") is True
    assert str(qml(root, "materialMaximize").property("accessName")) == "Maximize"


def test_the_slim_strip_on_focus_keeps_back_and_the_buttons_apart_and_back_works(
    qapp: QApplication, material_window: NativeWindow
) -> None:
    root = show_material(qapp, material_window)
    material_window._open_focus_screen()
    pump(qapp, 40)
    focus = material_window._material_page.bridge.focus
    assert focus.open
    assert root.property("slimBar") is True
    strip, buttons, back = (qml(root, n) for n in ("materialDragArea", "materialWindowButtons", "focusBack"))
    assert strip.property("visible") is True and buttons.property("visible") is True
    assert _top(buttons) >= 0 and _top(buttons) + buttons.height() <= 40
    assert not _overlap(_rect(back), _rect(strip)), "a press on Back must never start a window move"
    assert not _overlap(_rect(back), _rect(buttons))
    _click(qapp, material_window, back)
    assert not focus.open, "Back still works"


def test_with_the_system_bar_the_header_is_todays_layout(
    qapp: QApplication, tmp_path_factory: pytest.TempPathFactory, tmp_path: Path
) -> None:
    # The bridge reads the choice once at build, so the look file must say it before the window opens.
    made = account(qapp, tmp_path_factory.getbasetemp() / "light-account")
    look = json.loads(made.look) if made.look else {}
    look["material"] = {**look.get("material", {}), "systemBar": True}
    window, api = open_light_window(qapp, tmp_path, replace(made, look=json.dumps(look).encode()))
    try:
        root = show_material(qapp, window)
        window.resize(850, 800)
        pump(qapp, 40)
        _check_the_system_bar_layout(root)
    finally:
        _close(window)
        api.close()
        look_file().unlink(missing_ok=True)


def _check_the_system_bar_layout(root: QObject) -> None:
    assert root.property("ownBar") is False
    assert qml(root, "materialClockPill").property("visible") is True, "the clock stays above 800 px"
    for name in ("materialWindowButtons", "materialDragArea", "materialResizeEdges", "materialFrameOutline"):
        assert qml(root, name).property("visible") is False, name
    assert qml(root, "materialLogo").height() == 0
    assert _top(qml(root, "accountLayer")) == 0, "sign-in and setup start at the top with the system bar"
    stage = qml(root, "materialStage")
    assert _left(stage) + stage.width() == root.property("width"), "no edge inset with the system bar"
    rail, fab = qml(root, "materialRail"), qml(root, "materialFab")
    assert _top(fab) == _top(rail) + 12, "the + is at the top of the rail"
    title, tools = qml(root, "materialTitle"), qml(root, "materialMore").parentItem()
    assert _left(title) + title.width() + 12 == pytest.approx(_left(tools)), "the title reaches the tools"
    right_of_tools = _left(tools) + tools.width()
    assert right_of_tools == pytest.approx(
        _left(qml(root, "materialTop")) + qml(root, "materialTop").width() - 12
    )
