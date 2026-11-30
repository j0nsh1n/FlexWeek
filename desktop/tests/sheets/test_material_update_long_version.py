"""The update pop-up's left card holds a developer build's long version whole (J45).

A developer build's version reads "1.5.0.202611280639 (0c87be1)". The card is about 230 px wide at 1280x800,
and the heading text sat in a column with no width, so it ran past the card's edge and was cut off.
Expected values: every word of the version is on screen, inside the card, and spoken in full.
"""

# ruff: noqa: F811  (pytest fixtures imported by name)
from __future__ import annotations

import pytest

pytest.importorskip("PySide6")

from PySide6.QtCore import QObject, QPointF  # noqa: E402
from PySide6.QtGui import QAccessible  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from desktop.native.window import NativeWindow  # noqa: E402
from desktop.tests.light_app import window  # noqa: E402,F401
from desktop.tests.material_support import pump  # noqa: E402
from desktop.tests.sheets.test_material_info_sheets import (  # noqa: E402
    NOTES,
    _material,
    _one,
    _sheets,
    _update_rig,
)
from desktop.tests.week.support_material import _text_size  # noqa: E402
from desktop.tests.window_support import qapp  # noqa: E402,F401

DEVELOPER_VERSION = "1.5.0.202611280639 (0c87be1)"


def right_edge(item: QObject, width: float) -> float:
    return item.mapToScene(QPointF(width, 0)).x()


def open_update(
    qapp: QApplication,
    window: NativeWindow,
    monkeypatch: pytest.MonkeyPatch,
    size: tuple[int, int] = (1280, 800),
) -> QObject:
    _update_rig(window, monkeypatch)
    root, _quick = _material(qapp, window)
    # Showing Material resets the window to 1280x800, so a narrower window is set after it.
    window.resize(*size)
    pump(qapp, 20)
    assert int(root.property("width")) == size[0], "the window is not the width this case is about"
    window._update_asked = True
    window._on_update_found({"version": DEVELOPER_VERSION, "notes": NOTES})
    pump(qapp, 40)
    assert _sheets(window).property("kind") == "update"
    return root


def check_version_fits(root: QObject) -> None:
    card = _one(root, "updateSummary")
    card_right = right_edge(card, float(card.property("width")))
    words = f"Version {DEVELOPER_VERSION}"
    line = _one(root, "updateVersion")
    assert str(line.property("text")) == words
    assert right_edge(line, float(line.property("contentWidth"))) <= card_right, (
        "the version runs past its card"
    )
    assert line.property("truncated") is False, "the version is cut off"
    assert QAccessible.queryAccessibleInterface(line).text(QAccessible.Text.Name) == words


@pytest.mark.parametrize("size", [(1280, 800), (800, 600)])
def test_a_developer_version_stays_inside_the_update_card(
    qapp: QApplication, window: NativeWindow, monkeypatch: pytest.MonkeyPatch, size: tuple[int, int]
) -> None:
    check_version_fits(open_update(qapp, window, monkeypatch, size))
    _sheets(window).forceClose()
    pump(qapp)


def test_a_developer_version_stays_inside_the_update_card_at_large_text(
    qapp: QApplication, window: NativeWindow, monkeypatch: pytest.MonkeyPatch
) -> None:
    _material(qapp, window)
    with _text_size(window, qapp, "large"):
        check_version_fits(open_update(qapp, window, monkeypatch))
        _sheets(window).forceClose()
        pump(qapp)
