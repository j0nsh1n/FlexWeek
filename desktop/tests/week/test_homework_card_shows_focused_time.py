"""A homework card that is waiting for a time shows how long it has been focused on, as "Focused 25 of 60
min", and nothing extra while no minutes are focused. Wording is Jonathan's pick of 2026-11-28."""

# ruff: noqa: F811
from __future__ import annotations

from datetime import timedelta

import pytest

pytest.importorskip("PySide6")

from desktop.tests.week.support_material import (
    _homework,
    _named,
    _pump,
    _reset,
    _week_monday,
    material_window,  # noqa: F401
)
from desktop.tests.window_support import look_file, qapp, settled  # noqa: F401


def test_a_waiting_card_shows_the_minutes_focused_of_its_estimate(qapp, window) -> None:
    root = _reset(window, qapp)
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    _homework(window, "poster", "Science poster", 60, due)
    _homework(window, "sheet", "Math worksheet", 30, due)
    settled(qapp, window)
    window.session.assignments["poster"]["focus_minutes"] = 25
    window.session.week_changed.emit()
    _pump(qapp)
    shown = [
        str(item.property("text")) for item in _named(root, "homeworkFocused") if item.property("visible")
    ]
    assert shown == ["Focused 25 of 60 min"]
