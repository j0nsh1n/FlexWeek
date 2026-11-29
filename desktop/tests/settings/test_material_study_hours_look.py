"""The Study hours editor in Settings > Planning hours draws with real colours (J43).

Expected behaviour:
1. Opening the editor and adding a row logs no "Unable to assign [undefined] to QColor".
2. The From, To and "Only for (optional)" labels are 12 px muted ink, like the editor's own help text.
3. Each hours card has a 1 px outline-variant border and a 12 px radius, on the card surface.
"""

# ruff: noqa: F811  (pytest fixtures imported by name)

from __future__ import annotations

import pytest

pytest.importorskip("PySide6")

from PySide6.QtCore import QObject, qInstallMessageHandler
from PySide6.QtGui import QColor
from PySide6.QtQml import QQmlProperty
from PySide6.QtWidgets import QApplication

from desktop.native.window import NativeWindow
from desktop.tests.light_app import window  # noqa: F401
from desktop.tests.settings.support_material_settings import (
    _named,
    _open_settings,
    _panel,
    _pump,
    _visuals,
)
from desktop.tests.window_support import qapp  # noqa: F401


def _label(field: QObject, words: str) -> QObject:
    found = [item for item in _visuals(field) if str(item.property("text") or "") == words]
    assert found, words
    return found[0]


def test_study_hours_editor_has_no_blank_colours_and_the_card_is_drawn_to_the_target(
    qapp: QApplication, window: NativeWindow
) -> None:
    messages: list[str] = []
    previous = qInstallMessageHandler(lambda _kind, _context, text: messages.append(text))
    try:
        root = _open_settings(qapp, window, "planning")
        _panel(window).addWorkPreset("After school")
        _pump(qapp)
    finally:
        qInstallMessageHandler(previous)
    assert not [text for text in messages if "Unable to assign" in text], messages

    muted = QColor(_named(root, "noStudyHours")[0].property("color"))
    assert muted.isValid() and muted.alpha() == 255
    for name, words in (("workStart0", "From"), ("workEnd0", "To"), ("workSubject0", "Only for (optional)")):
        label = _label(_named(root, name)[0], words)
        assert QColor(label.property("color")) == muted, name
        assert int(label.property("font").pixelSize()) == 12, name

    card = _named(root, "workWindowCard0")[0]
    assert float(card.property("radius")) == 12
    assert float(QQmlProperty.read(card, "border.width")) == 1
    border_colour = QColor(QQmlProperty.read(card, "border.color"))
    assert border_colour.isValid() and border_colour != QColor("black")
    assert QColor(card.property("color")).isValid() and QColor(card.property("color")) != QColor("black")
