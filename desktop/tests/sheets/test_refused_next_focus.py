# ruff: noqa: F811
"""A refused Next or Save in Add fixed time and Add homework: the keyboard goes to the first bad field, a
screen reader hears the words once, the words show once under that field, and Next looks held back.

Expected words come from the audit of developer build 0c87be1 (J32): "Give it a title." in both sheets and
"End needs to be later than Start (HH:MM)." under End.
"""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PySide6")

from PySide6.QtCore import QObject  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from desktop.native.material import bridge_sheets  # noqa: E402
from desktop.native.window import NativeWindow  # noqa: E402
from desktop.tests.material_support import (  # noqa: E402
    focus_quick,
    pump,
    qml,
    quick_window_of,
    show_material,
    visuals,
)
from desktop.tests.sheets.support_material_sheet_fixtures import (  # noqa: E402,F401
    open_light,
    qapp,
    settle,
    sheets,
    shell,
)

TITLE = "Give it a title."


@pytest.fixture
def said(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    words: list[str] = []
    monkeypatch.setattr(bridge_sheets, "announce", lambda _window, note, **_kw: words.append(note))
    return words


def _held(shell: NativeWindow) -> QObject:
    held = quick_window_of(shell).activeFocusItem()
    assert held is not None
    return held


def _shown(root: QObject, words: str) -> int:
    return sum(1 for item in visuals(root) if item.isVisible() and str(item.property("text") or "") == words)


def _when_step_with_end_at_start(sheets) -> str:
    sheets.openBlock()
    sheets.setText("title", "Chess club")
    sheets.next()
    assert sheets.form["step"] == 1
    hours, minutes = sheets.form["start"].split(":")
    sheets.setNumber("end", int(hours) * 60 + int(minutes))
    return f"End needs to be later than Start ({sheets.form['start']})."


def test_a_refused_next_on_a_bad_end_moves_focus_to_end_and_says_it_once(
    qapp: QApplication, shell: NativeWindow, sheets, said: list[str]
) -> None:
    root = show_material(qapp, shell)
    shell.activateWindow()
    focus_quick(shell)
    words = _when_step_with_end_at_start(sheets)
    pump(qapp, 40)
    qml(root, "blockNext").forceActiveFocus()
    said.clear()
    sheets.next()
    pump(qapp, 60)
    assert sheets.form["step"] == 1
    assert _held(shell).objectName() == "blockEnd"
    assert said == [words]
    sheets.next()
    pump(qapp, 60)
    assert said == [words, words]
    assert _shown(root, words) == 1
    assert qml(root, "blockEndProblem").property("text") == words
    assert sheets.form["durationLine"] == ""


def test_a_blank_title_moves_focus_to_the_title_and_next_looks_held_back(
    qapp: QApplication, shell: NativeWindow, sheets, said: list[str]
) -> None:
    root = show_material(qapp, shell)
    shell.activateWindow()
    focus_quick(shell)
    sheets.openBlock()
    pump(qapp, 40)
    next_button = qml(root, "blockNext")
    ready = next_button.property("fill")
    assert next_button.property("held") is False
    next_button.forceActiveFocus()
    said.clear()
    sheets.next()
    pump(qapp, 60)
    assert _held(shell).parentItem().objectName() == "blockTitle"
    assert said == [TITLE]
    assert _shown(root, TITLE) == 1
    assert next_button.property("held") is True
    assert next_button.property("fill") != ready
    assert next_button.property("enabled") is True
    sheets.setText("title", "Chess club")
    pump(qapp, 30)
    assert next_button.property("held") is False
    assert next_button.property("fill") == ready


def test_a_blank_homework_title_says_the_same_words_and_moves_focus_to_it(
    qapp: QApplication, shell: NativeWindow, sheets, said: list[str]
) -> None:
    root = show_material(qapp, shell)
    shell.activateWindow()
    focus_quick(shell)
    sheets.openHomework()
    pump(qapp, 40)
    next_button = qml(root, "homeworkNext")
    next_button.forceActiveFocus()
    said.clear()
    sheets.next()
    pump(qapp, 60)
    assert sheets.form["titleProblem"] == TITLE
    assert _held(shell).parentItem().objectName() == "homeworkTitle"
    assert said == [TITLE]
    assert _shown(root, TITLE) == 1
    assert next_button.property("held") is True


def test_typing_in_a_sheet_does_not_say_the_old_refusal_again(
    qapp: QApplication, shell: NativeWindow, sheets, said: list[str]
) -> None:
    show_material(qapp, shell)
    sheets.openBlock()
    sheets.next()
    assert said == [TITLE]
    sheets.setText("title", "C")
    sheets.setText("title", "")
    assert said == [TITLE]
