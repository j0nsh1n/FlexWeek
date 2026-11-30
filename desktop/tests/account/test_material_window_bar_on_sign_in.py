"""The slim window strip over sign-in, the recovery codes and first-run setup: its buttons and drag strip
sit in a row of their own, so no control of those pages (the setup step pills above all) is under them."""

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


def _nothing_under_the_strip(window: NativeWindow) -> None:
    root = root_of(window)
    assert root.property("slimBar") is True
    buttons, strip = qml(window, "materialWindowButtons"), qml(window, "materialDragArea")
    assert buttons.property("visible") is True and strip.property("visible") is True
    keep_out = [_rect(buttons), _rect(strip)]
    layer = qml(window, "accountLayer")
    assert _rect(layer).top() >= max(r.bottom() for r in keep_out) - 0.5, "the page starts below the strip"
    for visual in _everything_under(layer):
        if not visual.isVisible() or visual.width() <= 0 or visual.height() <= 0:
            continue
        for blocked in keep_out:
            assert not _shares_area(_rect(visual), blocked), str(visual.objectName())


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
    _nothing_under_the_strip(window)

    bridge = account(window)
    create(qapp, window, f"bar_student_{width}")
    pump(qapp, 40)
    assert bridge.phase == "recovery"
    _nothing_under_the_strip(window)

    through_recovery(qapp, window)
    pump(qapp, 40)
    assert bridge.phase == "setup"
    _nothing_under_the_strip(window)
    steps = named(window, "setupStep0") + named(window, "setupStep1") + named(window, "setupStep2")
    assert steps, "the step pills are on the page"
    buttons = _rect(qml(window, "materialWindowButtons"))
    for pill in steps:
        assert not _shares_area(_rect(pill), buttons)
