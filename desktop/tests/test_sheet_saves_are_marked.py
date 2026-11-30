"""Every save a sheet makes is marked, so a failure says "Couldn't save" on the sheet, and the marked
methods stay under the bridge lock test.

The saves are the sheet's Add/Save, the answer to "Change <name>?", the alarm's Save and the paste or copy
preview's Save. A save that is not marked says the general words on a snackbar the open sheet covers. A
helper split off a marked method would leave its lines outside the bridge lock test
(backend/tests/test_bridges_hold_no_screen_logic.py), so the marking sits in the methods it already lists."""

from __future__ import annotations

import ast
from pathlib import Path

from backend.tests.test_bridges_hold_no_screen_logic import SHEETS_BRIDGE_MOVED

ROOT = Path(__file__).resolve().parents[2]
SAVES = {"save", "saveAlarm", "savePreview", "_answer_save"}


def _marked_methods() -> set[str]:
    tree = ast.parse((ROOT / "desktop/native/material/bridge_sheets.py").read_text(encoding="utf-8"))
    bridge = next(
        node for node in ast.walk(tree) if isinstance(node, ast.ClassDef) and node.name == "SheetsBridge"
    )
    found: set[str] = set()
    for method in bridge.body:
        if not isinstance(method, ast.FunctionDef):
            continue
        for node in ast.walk(method):
            if isinstance(node, ast.Call) and ast.unparse(node.func) == "error_log.saving":
                found.add(method.name)
    return found


def test_every_sheet_save_is_marked_as_a_save() -> None:
    assert _marked_methods() == SAVES


def test_the_marked_methods_are_the_ones_the_bridge_lock_test_checks() -> None:
    assert _marked_methods() <= set(SHEETS_BRIDGE_MOVED)
