"""Pictures from the views lane's group G06: the focus strip and Material's focus screen. The lead
gathers this fragment into screens_focus.py.

Each one is what an old pixel, position or style-property test read back."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtWidgets import QApplication

from desktop.native.calendar import sunday_due
from desktop.tests.material_support import pump, show_material
from desktop.tests.pictures.screen import Screen
from desktop.tests.sheets.support_material_pictures import settle

if TYPE_CHECKING:
    from desktop.native.window import NativeWindow

MATERIAL_SOURCES = ("desktop/native/material", "desktop/native/window.py")


def _material_focus(running: bool, paused: bool = False):
    def prepare(window: NativeWindow) -> object:
        app = QApplication.instance()
        show_material(app, window)
        window._open_focus_screen()
        pump(app)
        focus = window._material_page.bridge.focus
        if running:
            focus.begin()
            pump(app)
        if paused:
            focus.togglePause()
            pump(app)
        return None

    return prepare


def _homework_run_to_its_end(window: NativeWindow, narrow: bool = False) -> None:
    """A 30-minute homework session started on its block and run to 00:00, on the Focus screen."""
    app = QApplication.instance()
    session = window.session
    show_material(app, window)
    if narrow:
        # At the 800 px window minimum the three buttons still fit on one line, so a phone-narrow window.
        window.setMinimumSize(min(480, window.minimumWidth()), min(720, window.minimumHeight()))
        window.resize(480, 720)
        window._material_page.bridge._settings_bridge.setTextSize("larger")
        pump(app)
    session.add_homework(
        {
            "id": "essay",
            "title": "History essay",
            "due": sunday_due(session.week_start),
            "estimate_min": 30,
            "revision": 0,
        }
    )
    session.save()
    settle(window)
    block = next(item for item in session.blocks if item.get("assignment_id") == "essay")
    block.update({"start": "16:00", "days": [0], "duration_min": 30})
    session.add_block(block)
    session.save()
    settle(window)
    window._open_focus_screen()
    pump(app)
    session.start_focus(block["id"], block["days"][0])
    pump(app)
    session.focus["endsAt"] = session.now_ms() - 1
    session.tick_focus()
    settle(window)
    pump(app, 30)


def _homework_run_to_its_end_narrow(window: NativeWindow) -> None:
    _homework_run_to_its_end(window, narrow=True)


def _break_notice(window: NativeWindow) -> None:
    """A 2-minute Quick focus run to 00:00 with the chime off: the break starts and the notice says so."""
    app = QApplication.instance()
    session = window.session
    show_material(app, window)
    window._open_focus_screen()
    pump(app)
    session.preferences = {**(session.preferences or {}), "timer_work_min": 2, "end_chime": False}
    session.material_owns = lambda: True
    session.start_quick_focus()
    pump(app)
    session.focus["endsAt"] = session.now_ms() - 1
    session.tick_focus()
    settle(window)
    pump(app, 30)


SCREENS: list[Screen] = [
    Screen(
        id="focus.material_ready",
        area="focus",
        prepare=_material_focus(running=False),
        checks=(
            "Material's Focus screen before Start. Exactly one filled button is visible: Start. Pause, "
            "Skip and Finish are not shown."
        ),
        sources=MATERIAL_SOURCES,
        styles=("material",),
    ),
    Screen(
        id="focus.material_running",
        area="focus",
        prepare=_material_focus(running=True),
        checks=(
            "Material's Focus screen with a timer running. Exactly one filled button is visible: Pause. "
            "Skip and Finish are not filled. Pause, Skip and Finish keep the same left edge and width "
            "when the timer is paused (compare focus.material_paused)."
        ),
        sources=MATERIAL_SOURCES,
        styles=("material",),
    ),
    Screen(
        id="focus.material_paused",
        area="focus",
        prepare=_material_focus(running=True, paused=True),
        checks=(
            "Material's Focus screen paused: the first button reads Resume and is still the one filled "
            "button, never two filled at once. Pause or Resume, Skip and Finish are at the same left "
            "edge with the same width as in focus.material_running."
        ),
        sources=MATERIAL_SOURCES,
        styles=("material",),
    ),
    Screen(
        id="focus.material_homework_ended",
        area="focus",
        prepare=_homework_run_to_its_end,
        checks=(
            "Material's Focus screen after a homework session ran to 00:00. Three buttons are shown: "
            "'Done for now', 'Homework finished' and 'Take a break', not 'Finished'. Under the words "
            "that the session finished the muted line reads \"You've focused 30 min on this homework in "
            "total.\" The buttons sit on one line and none runs past the screen's edge."
        ),
        sources=MATERIAL_SOURCES,
        styles=("material",),
    ),
    Screen(
        id="focus.material_break_notice",
        area="focus",
        prepare=_break_notice,
        checks=(
            "Material's Focus screen right after a focus phase ended: the timer is in Break and a "
            'notice at the bottom of the screen reads "Focus done, break started." The notice is '
            "fully on the screen, in the same style as the week's own snackbar."
        ),
        sources=MATERIAL_SOURCES,
        styles=("material",),
    ),
    Screen(
        id="focus.material_homework_ended_narrow",
        area="focus",
        prepare=_homework_run_to_its_end_narrow,
        checks=(
            "The same ended homework session as focus.material_homework_ended on a 480x720 window at "
            "Larger text: 'Done for now', 'Homework finished' and 'Take a break' stack on "
            "their own lines in that order, each centred, top to bottom, and every button lies "
            "inside the screen's column. The total line under the heading wraps instead of being cut off."
        ),
        sources=MATERIAL_SOURCES,
        styles=("material",),
    ),
]
