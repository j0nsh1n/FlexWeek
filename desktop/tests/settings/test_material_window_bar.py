"""The window frame choice: FlexWeek draws its own bar unless this computer's switch is on at startup."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from desktop.native.window import NativeWindow
from desktop.tests.light_app import _close, account, open_light_window, window  # noqa: F401
from desktop.tests.settings.support_material_settings import (
    _bridge,
    _click,
    _material_file,
    _named,
    _open_settings,
    _panel,
)
from desktop.tests.waiting import wait_until
from desktop.tests.window_support import look_file, qapp  # noqa: F401

# ruff: noqa: F811

FRAMELESS = Qt.WindowType.FramelessWindowHint


def test_the_window_draws_its_own_bar_by_default(qapp: QApplication, window: NativeWindow) -> None:
    page = window._ensure_material()
    assert page is not None
    assert page.bridge.property("ownBar") is True
    assert page.flags() & FRAMELESS


def test_a_saved_system_bar_choice_gives_the_stock_frame_at_the_next_build(
    qapp: QApplication, tmp_path_factory: pytest.TempPathFactory, tmp_path: Path
) -> None:
    # The bridge reads the choice once at build, so the look file must say it before the window opens.
    made = account(qapp, tmp_path_factory.getbasetemp() / "light-account")
    look = json.loads(made.look) if made.look else {}
    look["material"] = {**look.get("material", {}), "systemBar": True}
    window, api = open_light_window(qapp, tmp_path, replace(made, look=json.dumps(look).encode()))
    try:
        page = window._ensure_material()
        assert page is not None
        assert page.bridge.property("ownBar") is False
        assert not page.flags() & FRAMELESS
    finally:
        _close(window)
        api.close()
        look_file().unlink(missing_ok=True)


def test_the_switch_saves_now_and_waits_for_a_restart(qapp: QApplication, window: NativeWindow) -> None:
    root = _open_settings(qapp, window, "computer")
    bridge = _bridge(window)
    row = _named(root, "row_systemBar")[0]
    assert row.property("title") == "Use the system window bar"
    assert "next time FlexWeek starts" in str(row.property("subtitle"))
    assert _named(root, "systemBar")[0].property("checked") is False

    _click(qapp, window, _named(root, "systemBar")[0])
    wait_until(qapp, lambda: _material_file().get("systemBar") is True)
    assert bridge.property("ownBar") is True, "the running window keeps the frame it was built with"
    assert window._material_page.flags() & FRAMELESS

    _click(qapp, window, _named(root, "shortcuts")[0])
    wait_until(qapp, lambda: _material_file().get("shortcuts") is False)
    assert _material_file().get("systemBar") is True, "another setting must not drop the choice"

    _click(qapp, window, _named(root, "systemBar")[0])
    wait_until(qapp, lambda: "systemBar" not in _material_file())


def test_importing_a_shared_look_keeps_this_computers_window_bar_choice(
    qapp: QApplication, window: NativeWindow
) -> None:
    root = _open_settings(qapp, window, "computer")
    _click(qapp, window, _named(root, "systemBar")[0])
    wait_until(qapp, lambda: _material_file().get("systemBar") is True)

    panel = _panel(window)
    panel.openAdvanced()
    panel.setCorner(4)
    panel.exportLook()
    shared = str(panel.property("state")["exportText"])
    assert "systemBar" not in shared
    panel.resetAdvanced()
    panel.importText(shared)
    assert panel.property("state")["importError"] == ""
    panel.done()
    wait_until(qapp, lambda: _material_file().get("advanced", {}).get("corner") == 4)
    assert _material_file().get("systemBar") is True, "a shared look must not change this computer's frame"
