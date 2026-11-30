"""What a student sees when focus ends: the End question counts the full session even from the Break that
follows it, the end says so in words, and a finished homework session asks Done for now or Homework
finished. Expected words and minutes are Jonathan's picks of 2026-11-28, not read back from the code."""

# ruff: noqa: F811  (pytest fixtures imported by name)
from __future__ import annotations

import pytest

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication

from desktop.native.window import WINDOW_MIN_WIDTH, NativeWindow
from desktop.tests.focus.support_focus_screen import (  # noqa: F401
    homework,
    material_focus_window,
    rules,
    run_out,
    settled,
    start,
)
from desktop.tests.material_support import pump, qml, show_material
from desktop.tests.window_support import qapp  # noqa: F401


def _open_focus(qapp: QApplication, window: NativeWindow):
    root = show_material(qapp, window)
    window._open_focus_screen()
    pump(qapp)
    return root, window._material_page.bridge.focus


def test_a_full_two_minute_quick_focus_counts_two_minutes_at_finish_during_the_break(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    _root, focus = _open_focus(qapp, window)
    with rules(window, timer_work_min=2):
        assert window.session.start_quick_focus() is True
        run_out(qapp, window)
        pump(qapp)
        assert window.session.focus["phase"] == "break"
        assert focus.endQuestion == "You've done 2 min of Quick focus."


def test_finishing_partway_still_counts_the_whole_minutes_done(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    _root, focus = _open_focus(qapp, window)
    with rules(window, timer_work_min=2):
        assert window.session.start_quick_focus() is True
        session = window.session
        session.focus["endsAt"] = session.now_ms() + 60_000
        pump(qapp)
        assert focus.endQuestion == "You've done 1 min of Quick focus."


def test_the_end_of_a_focus_phase_says_the_break_started_even_with_the_chime_off(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    said: list[str] = []
    window.session.status.connect(said.append)
    with rules(window, timer_work_min=2, end_chime=False):
        assert window.session.start_quick_focus() is True
        run_out(qapp, window)
        assert "Focus done, break started." in said


def test_finish_during_the_break_does_not_credit_the_homework_a_second_time(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    only = homework(qapp, window, "essay4", 2)[0]
    _root, focus = _open_focus(qapp, window)
    assert start(window, only)
    run_out(qapp, window)
    pump(qapp)
    # A homework session waits at "ended" until the student asks for the break.
    assert window.session.focus["phase"] == "ended"
    assert window.session.assignments["essay4"]["focus_minutes"] == 30
    focus.takeBreak()
    pump(qapp)
    assert window.session.focus["phase"] == "break"
    assert "You've done 30 min of" in focus.endQuestion
    focus.confirmEnd()
    settled(qapp, window)
    assert window.session.assignments["essay4"]["focus_minutes"] == 30


def test_a_finished_homework_session_offers_done_for_now_and_homework_finished_with_the_total(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    only = homework(qapp, window, "essay5", 1)[0]
    root, _focus = _open_focus(qapp, window)
    assert start(window, only)
    run_out(qapp, window)
    pump(qapp)
    assert window.session.focus["phase"] == "ended"
    assert qml(root, "focusDoneForNow").property("visible") is True
    assert str(qml(root, "focusDoneForNow").property("text")) == "Done for now"
    assert qml(root, "focusFinished").property("visible") is True
    assert str(qml(root, "focusFinished").property("text")) == "Homework finished"
    assert str(qml(root, "focusTotal").property("text")) == "You've focused 30 min on this homework in total."


def test_done_for_now_ends_the_session_and_leaves_the_homework_open_with_its_minutes(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    only = homework(qapp, window, "essay6", 1)[0]
    _root, focus = _open_focus(qapp, window)
    assert start(window, only)
    run_out(qapp, window)
    pump(qapp)
    focus.doneForNow()
    settled(qapp, window)
    assert window.session.focus is None
    assert not focus.open
    assert window.session.assignments["essay6"].get("completed") is not True
    assert window.session.assignments["essay6"]["focus_minutes"] == 30


def test_homework_finished_marks_the_homework_done(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    only = homework(qapp, window, "essay7", 1)[0]
    _root, focus = _open_focus(qapp, window)
    assert start(window, only)
    run_out(qapp, window)
    pump(qapp)
    focus.markFinished()
    settled(qapp, window)
    assert window.session.assignments["essay7"]["completed"] is True
    assert not focus.open


def test_a_running_session_shows_no_total_line(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    only = homework(qapp, window, "essay8", 1)[0]
    root, _focus = _open_focus(qapp, window)
    assert start(window, only)
    pump(qapp)
    assert str(qml(root, "focusTotal").property("text")) == ""
    assert qml(root, "focusDoneForNow").property("visible") is False


def test_the_break_notice_is_shown_on_the_focus_screen_while_it_is_open(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    root, _focus = _open_focus(qapp, window)
    with rules(window, timer_work_min=2, end_chime=False):
        assert window.session.start_quick_focus() is True
        run_out(qapp, window)
        pump(qapp)
        notice = qml(root, "focusNotice")
        assert notice.property("visible") is True
        assert str(notice.property("message")) == "Focus done, break started."
        # The week's own snackbar is under the Focus screen, so only one of the two is on show.
        assert qml(root, "materialSnackbar").property("visible") is False


def test_the_week_keeps_its_own_snackbar_when_the_focus_screen_is_closed(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    root = show_material(qapp, window)
    window._material_page.bridge.note("Saved")
    pump(qapp)
    assert qml(root, "materialSnackbar").property("visible") is True
    assert qml(root, "focusNotice").property("visible") is False


def test_the_ended_buttons_wrap_inside_the_screen_at_large_text(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    only = homework(qapp, window, "essay9", 1)[0]
    root, _focus = _open_focus(qapp, window)
    # A phone-narrow window with the largest text, so the buttons cannot fit on one line. The window minimum
    # is 800, where they still fit, so it is lowered first and restored after.
    window.setMinimumWidth(480)
    try:
        _check_the_buttons_wrap(qapp, window, root, only)
    finally:
        window.setMinimumWidth(WINDOW_MIN_WIDTH)
        window.resize(1280, 800)
        pump(qapp, 10)


def _check_the_buttons_wrap(qapp: QApplication, window: NativeWindow, root, only) -> None:
    window.resize(480, 700)
    window._material_page.bridge._settings_bridge.setTextSize("larger")
    pump(qapp)
    assert start(window, only)
    run_out(qapp, window)
    pump(qapp)
    actions = qml(root, "focusActions")
    names = ("focusDoneForNow", "focusFinished", "focusTakeBreak")
    buttons = [qml(root, name) for name in names]
    assert all(button.property("visible") is True for button in buttons)
    width = float(actions.property("width"))
    if float(actions.property("natural")) <= width + 1:
        pytest.fail("the buttons fit on one line here, so this setup no longer shows wrapping")
    # They wrapped: each button takes its own line.
    assert max(float(b.property("y")) for b in buttons) > min(float(b.property("y")) for b in buttons)
    # Every button lies inside the row, and the row stays inside the screen's column.
    assert all(float(b.property("x")) + float(b.property("width")) <= width + 1 for b in buttons)
    assert width <= float(qml(root, "materialFocus").property("width")) - 48 + 1
    # Same order, top to bottom.
    positions = [(float(b.property("y")), float(b.property("x"))) for b in buttons]
    assert positions == sorted(positions)
    # Each wrapped button sits centred in the column, not against its left edge.
    for button in buttons:
        centre = float(button.property("x")) + float(button.property("width")) / 2
        assert abs(centre - width / 2) <= 1, button.objectName()


def test_the_pause_button_keeps_its_width_when_it_turns_into_resume(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    root, focus = _open_focus(qapp, window)
    with rules(window, timer_work_min=2):
        assert window.session.start_quick_focus() is True
        pump(qapp)
        pause = qml(root, "focusPause")
        running_width = float(pause.property("width"))
        assert running_width > 0
        focus.togglePause()
        pump(qapp)
        assert str(pause.property("text")) != "Pause"
        assert float(pause.property("width")) == running_width


def test_the_pause_button_is_no_wider_than_its_widest_label_needs(
    qapp: QApplication, material_focus_window: NativeWindow
) -> None:
    window = material_focus_window
    root, focus = _open_focus(qapp, window)
    with rules(window, timer_work_min=2):
        assert window.session.start_quick_focus() is True
        pump(qapp)
        pause = qml(root, "focusPause")
        focus.togglePause()
        pump(qapp)
        # Resume is the longer label, so the button needs exactly that label, the icon and its own padding.
        assert str(pause.property("text")) == "Resume"
        label = qml(pause, "label")
        need = (
            float(label.property("implicitWidth"))
            + float(pause.property("iconSize"))
            + 8
            + 2 * float(pause.property("padH"))
        )
        assert abs(float(pause.property("width")) - need) < 1
