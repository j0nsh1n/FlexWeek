"""The window bar over sign-in, the recovery codes and first-run setup: the page runs the full height; no
control or text sits under the window buttons; no control sits under the drag strip (plain words may, as on
any title bar); and sign-in and recovery scroll below the strip, so a scrolled field never passes under it."""

# ruff: noqa: F811  (pytest fixtures imported by name)

from __future__ import annotations

import pytest

pytest.importorskip("PySide6")

from PySide6.QtCore import QObject, QPointF, QRectF
from PySide6.QtWidgets import QApplication

from desktop.native.window import NativeWindow
from desktop.tests.account.support import (
    LightLaunches,
    account,
    create,
    material_launches,  # noqa: F401
    named,
    pump,
    qml,
    root_of,
    through_recovery,
)
from desktop.tests.window_support import qapp  # noqa: F401

WIDTHS = (800, 1000, 1280)


def _rect(item: QObject) -> QRectF:
    corner = item.mapToScene(QPointF(0, 0))
    return QRectF(corner.x(), corner.y(), item.width(), item.height())


def _shares_area(a: QRectF, b: QRectF) -> bool:
    both = a.intersected(b)
    return both.width() > 0.5 and both.height() > 0.5


def _is_control(item: QObject) -> bool:
    return bool(item.property("activeFocusOnTab"))


def _is_control_or_text(item: QObject) -> bool:
    return _is_control(item) or item.property("text") is not None


def _nothing_under_the_strip(window: NativeWindow, scroller_name: str | None = None) -> None:
    root = root_of(window)
    assert root.property("slimBar") is True
    buttons, strip = qml(window, "materialWindowButtons"), qml(window, "materialDragArea")
    assert buttons.property("visible") is True and strip.property("visible") is True
    layer = qml(window, "accountLayer")
    assert _rect(layer).top() == 0, "the page runs the full height, as with the system bar"
    for visual in _everything_under(layer):
        if not visual.isVisible() or visual.width() <= 0 or visual.height() <= 0:
            continue
        if _is_control_or_text(visual):
            assert not _shares_area(_rect(visual), _rect(buttons)), str(visual.objectName())
        if _is_control(visual):
            assert not _shares_area(_rect(visual), _rect(strip)), str(visual.objectName())
    if scroller_name is not None:
        found = [item for item in _everything_under(layer) if item.objectName() == scroller_name]
        assert found and found[0].isVisible(), f"{scroller_name} is not on the page"
        assert _rect(found[0]).top() >= _rect(strip).bottom(), f"{scroller_name} scrolls under the strip"


def _everything_under(item: QObject) -> list[QObject]:
    found: list[QObject] = []
    for child in item.childItems():
        found.append(child)
        found.extend(_everything_under(child))
    return found


@pytest.mark.parametrize("width", WIDTHS)
def test_sign_in_setup_and_recovery_pages_keep_clear_of_the_window_buttons(
    qapp: QApplication, material_launches: LightLaunches, width: int
) -> None:
    window = material_launches.launch()
    window.resize(width, 800)
    pump(qapp, 40)
    _nothing_under_the_strip(window, "authScroller")

    bridge = account(window)
    create(qapp, window, f"bar_student_{width}")
    pump(qapp, 40)
    assert bridge.phase == "recovery"
    _nothing_under_the_strip(window, "recoveryScroller")

    through_recovery(qapp, window)
    pump(qapp, 40)
    assert bridge.phase == "setup"
    _nothing_under_the_strip(window)
    steps = named(window, "setupStep0") + named(window, "setupStep1") + named(window, "setupStep2")
    assert steps, "the step pills are on the page"
    buttons = _rect(qml(window, "materialWindowButtons"))
    for pill in steps:
        assert not _shares_area(_rect(pill), buttons)
