"""The Material week's homework queue: Plan places it and Undo puts it back, the tags that say how
much room each piece has, dragging a card to the grid, and giving a card a time from the keyboard.
Expected values come from the spec and from the account's own data, not from what the QML prints.
How the disabled Plan button and the dropped block look is a picture (pictures/week_material.py)."""

# ruff: noqa: F811
from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from types import SimpleNamespace

import pytest

pytest.importorskip("PySide6")

from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from backend.tests.fake_clock import CLOCK
from desktop.native.material import bridge_week
from desktop.native.material.bridge_week import SLACK_TAGS, WeekBridge
from desktop.tests.material_support import quick_of, quick_window_of
from desktop.tests.waiting import wait_until
from desktop.tests.week.support_material import (
    NOW_DAY,
    _block_named,
    _bridge,
    _centre,
    _click,
    _drag,
    _homework,
    _named,
    _pref,
    _pump,
    _qml,
    _repeater_texts,
    _reset,
    _snack,
    _week_monday,
    material_window,  # noqa: F401
)
from desktop.tests.window_support import look_file, qapp, settled  # noqa: F401


def test_plan_places_the_queue_and_undo_puts_it_back(qapp, window) -> None:
    root = _reset(window, qapp)
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    _homework(window, "poster", "Science poster", 60, due)
    _homework(window, "sheet", "Math worksheet", 30, due)
    settled(qapp, window)
    _pump(qapp)
    plan = _qml(root, "planHomework")
    assert _qml(root, "homeworkCount").property("text") == "2"
    assert plan.property("enabled") is True
    waiting_before = {
        block["id"] for block in window.session.blocks if block.get("assignment_id") in ("poster", "sheet")
    }
    assert all(not block.get("start") for block in window.session.blocks if block["id"] in waiting_before)

    _click(window, plan)
    wait_until(qapp, lambda: _snack(window).startswith("Placed") and not window.session.busy)

    assert _snack(window) == "Placed 2 of 2"
    assert _qml(root, "homeworkCount").property("text") == "0"
    assert _qml(root, "homeworkEmptyText").property("text") == "Everything has a time."
    assert _qml(root, "homeworkEmpty").property("visible") is True
    titles = _repeater_texts(root, "weekBlocks", "title")
    assert "Science poster" in titles
    assert "Math worksheet" in titles
    placed = [block for block in window.session.blocks if block["id"] in waiting_before]
    assert all(block.get("start") for block in placed)

    # With nothing left to place the button is a text button and a click does nothing.
    plan = _qml(root, "planHomework")
    assert plan.property("enabled") is False
    assert plan.property("kind") == "text"
    note = _snack(window)
    _click(window, plan)
    assert _snack(window) == note

    # UNDO on the snackbar restores the queue and turns the button back on.
    bar = _qml(root, "materialSnackbar")
    _click(window, bar, dx=int(bar.property("width")) // 2 - 30)
    wait_until(
        qapp,
        lambda: not window.session.busy and _qml(root, "homeworkCount").property("text") == "2",
    )
    assert _qml(root, "planHomework").property("enabled") is True
    assert _qml(root, "homeworkEmpty").property("visible") is False
    assert _snack(window).startswith("Undid"), "Undo says what it did, with no Undo of its own"
    assert str(_bridge(window).property("snackAction")) == ""
    after = [block for block in window.session.blocks if block["id"] in waiting_before]
    assert all(not block.get("start") for block in after)
    texts = _repeater_texts(root, "homeworkRows", "homeworkTitle")
    assert sorted(texts) == ["Math worksheet", "Science poster"]


def test_the_top_bar_undo_also_restores_a_plan(qapp, window) -> None:
    root = _reset(window, qapp)
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    _homework(window, "poster", "Science poster", 60, due)
    settled(qapp, window)
    _pump(qapp)
    _click(window, _qml(root, "planHomework"))
    wait_until(qapp, lambda: _snack(window).startswith("Placed") and not window.session.busy)
    _pump(qapp)
    assert _qml(root, "homeworkCount").property("text") == "0"
    _click(window, _qml(root, "materialUndo"))
    wait_until(qapp, lambda: not window.session.busy and _qml(root, "homeworkCount").property("text") == "1")
    assert _qml(root, "planHomework").property("enabled") is True


def _place_now(window, qapp, root, key: str, title: str) -> None:
    """Place now on one card: the card menu's call, until the session has put it on the week."""
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    _homework(window, key, title, 30, due)
    settled(qapp, window)
    _pump(qapp)
    assert _qml(root, "homeworkCount").property("text") == "1"
    _bridge(window).week.planOne(key)
    wait_until(qapp, lambda: _snack(window).startswith("Placed") and not window.session.busy)
    _pump(qapp)
    assert _qml(root, "homeworkCount").property("text") == "0"
    assert next(b for b in window.session.blocks if b.get("assignment_id") == key).get("start")


def _press(window, key: Qt.Key, modifiers: Qt.KeyboardModifier = Qt.KeyboardModifier.NoModifier) -> None:
    QTest.keyClick(quick_of(window), key, modifiers)
    _pump(QApplication.instance())


def _waiting_again(window, qapp, root, key: str) -> None:
    wait_until(qapp, lambda: not window.session.busy and _qml(root, "homeworkCount").property("text") == "1")
    assert not next(b for b in window.session.blocks if b.get("assignment_id") == key).get("start")


def test_ctrl_z_undoes_place_now_like_the_snackbar_undo(qapp, window) -> None:
    root = _reset(window, qapp)
    _place_now(window, qapp, root, "sheet", "Math worksheet")
    _press(window, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    _waiting_again(window, qapp, root, "sheet")
    assert _snack(window).startswith("Undid"), "Undo says what it did, with no Undo of its own"
    assert str(_bridge(window).property("snackAction")) == ""
    assert window.session.can_redo()


@pytest.mark.parametrize(
    ("key", "modifiers"),
    [
        (Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier),
        (Qt.Key.Key_Y, Qt.KeyboardModifier.ControlModifier),
    ],
)
def test_ctrl_shift_z_and_ctrl_y_redo_what_ctrl_z_undid(
    qapp, window, key: Qt.Key, modifiers: Qt.KeyboardModifier
) -> None:
    root = _reset(window, qapp)
    _place_now(window, qapp, root, "sheet", "Math worksheet")
    _press(window, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    _waiting_again(window, qapp, root, "sheet")
    _press(window, key, modifiers)
    wait_until(qapp, lambda: not window.session.busy and _qml(root, "homeworkCount").property("text") == "0")
    assert next(b for b in window.session.blocks if b.get("assignment_id") == "sheet").get("start")
    assert not window.session.can_redo()


def test_ctrl_z_still_undoes_with_the_one_letter_shortcuts_off(qapp, window) -> None:
    root = _reset(window, qapp)
    path = look_file()
    path.write_text(json.dumps({"material": {"shortcuts": False}}))
    window._material_page.publish()
    _pump(qapp)
    assert _bridge(window).property("shortcuts") is False
    _place_now(window, qapp, root, "sheet", "Math worksheet")
    _press(window, Qt.Key.Key_Z)
    _pump(qapp)
    assert not window.session.can_redo()
    _press(window, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    _waiting_again(window, qapp, root, "sheet")


_UNDO_REDO_KEYS = (
    (Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier),
    (Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier),
    (Qt.Key.Key_Y, Qt.KeyboardModifier.ControlModifier),
)


def test_ctrl_z_in_a_text_field_leaves_the_schedule_alone(qapp, window) -> None:
    root = _reset(window, qapp)
    _place_now(window, qapp, root, "sheet", "Math worksheet")
    _bridge(window).addHomework()
    wait_until(qapp, lambda: _bridge(window).sheets.kind == "homework")
    _pump(qapp)
    title = _qml(root, "homeworkTitle")
    title.forceActiveFocus()
    _pump(qapp)
    # Each key is checked on its own: an undo followed by a redo would end where it started.
    for key, modifiers in _UNDO_REDO_KEYS:
        _press(window, key, modifiers)
        _pump(qapp, 6)
        assert not window.session.busy
        assert next(b for b in window.session.blocks if b.get("assignment_id") == "sheet").get("start"), key
        assert window.session.can_undo() and not window.session.can_redo(), key
    # A sheet that is open but whose focus is on a button, not a field, still keeps the keys: undoing
    # behind it would change the week under a form the student is filling in.
    cancel = _qml(root, "homeworkCancel")
    cancel.forceActiveFocus()
    _pump(qapp)
    held = quick_window_of(window).activeFocusItem()
    assert held is not None and held.objectName() != "fieldInput", held
    assert _bridge(window).sheets.kind == "homework"
    before = [dict(b) for b in window.session.blocks]
    for key, modifiers in _UNDO_REDO_KEYS:
        _press(window, key, modifiers)
        _pump(qapp, 6)
        assert not window.session.busy
        assert [dict(b) for b in window.session.blocks] == before, key
        assert window.session.can_undo() and not window.session.can_redo(), key
    _bridge(window).sheets.forceClose()

def test_ctrl_z_with_typed_words_in_a_text_field_takes_the_typing_back_and_leaves_the_schedule_alone(
    qapp, window
) -> None:
    root = _reset(window, qapp)
    _place_now(window, qapp, root, "sheet", "Math worksheet")
    _bridge(window).addHomework()
    wait_until(qapp, lambda: _bridge(window).sheets.kind == "homework")
    _pump(qapp)
    title = _qml(root, "homeworkTitle")
    title.forceActiveFocus()
    _pump(qapp)
    for letter in (Qt.Key.Key_A, Qt.Key.Key_B):
        _press(window, letter)
    assert str(title.property("text")) == "ab"
    _press(window, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    _pump(qapp, 6)
    assert str(title.property("text")) == "", "the field's own undo took the typing back"
    assert window.session.can_undo() and not window.session.can_redo(), "the week was left alone"
    assert next(b for b in window.session.blocks if b.get("assignment_id") == "sheet").get("start")



def test_place_now_that_changes_nothing_does_not_offer_undo(qapp, window) -> None:
    root = _reset(window, qapp)
    _place_now(window, qapp, root, "sheet", "Math worksheet")
    bridge = _bridge(window)
    bridge._clear_snack(bridge._snack)
    assert _snack(window) == ""
    # The same card again: the plan finds the same time, so nothing changes. UNDO here would take back
    # the first Place now, which the student did not just do.
    before = [dict(b) for b in window.session.blocks]
    bridge.week.planOne("sheet")
    wait_until(qapp, lambda: not window.session.busy and _snack(window) != "")
    _pump(qapp, 6)
    assert [dict(b) for b in window.session.blocks] == before
    assert str(bridge.property("snackAction")) == "", _snack(window)


def _homework_block(window, key: str) -> dict:
    return next(b for b in window.session.blocks if b.get("assignment_id") == key)


def _with_study_hours(window, qapp, hours: list[dict]) -> list[dict] | None:
    """Study hours saved for the account; returns what was there so the test can put it back."""
    before = window.session.preferences.get("work_windows")
    saved: list[bool] = []
    window.session.save_preferences({"work_windows": hours}, then=saved.append)
    wait_until(qapp, lambda: saved and not window.session.busy)
    assert saved == [True]
    return before


def _place_now_in_week(window, qapp, root, minutes: int) -> None:
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    _homework(window, "sheet", "Math worksheet", minutes, due)
    settled(qapp, window)
    _pump(qapp)
    assert _qml(root, "homeworkCount").property("text") == "1"
    _bridge(window).week.planOne("sheet")
    wait_until(qapp, lambda: _snack(window) != "" and not window.session.busy)
    _pump(qapp)


def test_place_now_on_a_card_places_the_waiting_session_not_the_pinned_one_that_passed(qapp, window) -> None:
    """A 2 h worksheet in two 1 h sessions: one pinned on Tuesday 16:00 (passed unfinished), one waiting.
    Place now on the waiting card places that one; it does not run into the passed session."""
    _reset(window, qapp)
    due = (_week_monday(window) + timedelta(days=5)).isoformat()
    _homework(window, "sheet", "Math worksheet", 120, due)
    settled(qapp, window)
    _pump(qapp)
    session = window.session
    passed = _homework_block(window, "sheet")
    passed.update({"duration_min": 60, "start": "16:00", "days": [1], "pinned": True})
    waiting = {key: value for key, value in passed.items() if key not in ("start", "pinned")}
    session.add_block({**waiting, "id": "sheet-waiting", "days": [3, 4]})
    session.save()
    wait_until(qapp, lambda: not session.busy and session.pending_save is None)
    window._material_page.publish()
    _pump(qapp)
    _bridge(window).week.planOne("sheet")
    wait_until(qapp, lambda: _snack(window) != "" and not session.busy)
    _pump(qapp)
    placed = next(b for b in session.blocks if b["id"] == "sheet-waiting")
    assert placed.get("start"), _snack(window)
    assert "required fields" not in _snack(window)
    kept = next(b for b in session.blocks if b["id"] == passed["id"])
    assert (kept["days"], kept["start"]) == ([1], "16:00")


def test_place_now_takes_the_first_free_gap_from_now_and_says_where(qapp, window) -> None:
    # Now is Thursday 19:00 and the History essay holds 18:45-19:45. The default 15-minute buffer
    # keeps the next block off it, so the first free start is Thursday 20:00. Left to its energy
    # hours (midday), the planner would put a 30-minute worksheet on Friday 14:45 instead.
    root = _reset(window, qapp)
    _place_now_in_week(window, qapp, root, 30)
    block = _homework_block(window, "sheet")
    assert (block["days"], block["start"]) == ([NOW_DAY], "20:00")
    assert block["duration_min"] == 30
    assert "prefer_earliest" not in block
    assert _snack(window) == "Placed Math worksheet on Thu 20:00."
    assert str(_bridge(window).property("snackAction")) == "UNDO"
    assert _qml(root, "homeworkCount").property("text") == "0"


def test_place_now_goes_to_the_next_day_when_nothing_fits_today(qapp, window) -> None:
    # Study hours leave Thursday only 20:00-20:30 after the essay and its buffer: too short for an hour.
    # Friday opens at 17:00. Saturday 12:00-17:00 is where the planner's energy rule would send it.
    root = _reset(window, qapp)
    hours = [
        {"days": [NOW_DAY], "start": "18:00", "end": "20:30"},
        {"days": [4], "start": "17:00", "end": "21:00"},
        {"days": [5], "start": "12:00", "end": "17:00"},
    ]
    before = _with_study_hours(window, qapp, hours)
    try:
        _place_now_in_week(window, qapp, root, 60)
        block = _homework_block(window, "sheet")
        assert (block["days"], block["start"]) == ([4], "17:00")
        assert block["duration_min"] == 60
        assert _snack(window) == "Placed Math worksheet on Fri 17:00."
    finally:
        _with_study_hours(window, qapp, before or [])


def test_place_now_with_no_room_this_week_says_so_and_offers_no_undo(qapp, window) -> None:
    root = _reset(window, qapp)
    before = _with_study_hours(window, qapp, [{"days": [NOW_DAY], "start": "20:00", "end": "20:30"}])
    try:
        _place_now_in_week(window, qapp, root, 60)
        assert not _homework_block(window, "sheet").get("start")
        assert _snack(window) == "No free time this week for Math worksheet."
        assert str(_bridge(window).property("snackAction")) == ""
        assert _qml(root, "homeworkCount").property("text") == "1"
    finally:
        _with_study_hours(window, qapp, before or [])


def test_ctrl_z_takes_back_a_place_now_in_one_step(qapp, window) -> None:
    root = _reset(window, qapp)
    _place_now_in_week(window, qapp, root, 30)
    assert _homework_block(window, "sheet")["start"] == "20:00"
    _press(window, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
    _waiting_again(window, qapp, root, "sheet")
    assert _snack(window).startswith("Undid"), "Undo says what it did, with no Undo of its own"
    assert str(_bridge(window).property("snackAction")) == ""
    # The one step was the placement: the essay is where it was.
    assert _homework_block(window, "essay")["start"] == "18:45"


def test_a_same_day_spread_says_so_in_the_snackbar(qapp, window) -> None:
    root = _reset(window, qapp)
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    window.session.add_homework(
        {
            "id": "spread-essay",
            "title": "History essay",
            "due": due,
            "estimate_min": 90,
            "revision": 0,
        },
        spread=True,
    )
    for key, minutes in (("spread-a", 60), ("spread-b", 30)):
        window.session.add_block(
            {
                "id": key,
                "title": "History essay",
                "kind": "flexible",
                "duration_min": minutes,
                "days": [4],
                "priority": 3,
                "energy": "medium",
                "assignment_id": "spread-essay",
            }
        )
    window.session.save()
    settled(qapp, window)
    _pump(qapp)
    window._material_page.publish()
    _pump(qapp)
    _click(window, _qml(root, "planHomework"))
    note = "Couldn't spread History essay over separate days, so two parts share Friday."
    wait_until(qapp, lambda: note in _snack(window) and not window.session.busy)
    assert note in _snack(window)


def test_plan_is_disabled_when_nothing_needs_a_time(qapp, window) -> None:
    root = _reset(window, qapp)
    assert _qml(root, "homeworkCount").property("text") == "0"
    assert _qml(root, "planHomework").property("enabled") is False
    assert _qml(root, "homeworkEmptyText").property("text") == "Everything has a time."
    assert _qml(root, "homeworkHeading").property("text") == "No time yet · drag onto a day"


def test_the_drawer_does_not_say_everything_has_a_time_for_a_missed_session(qapp, window) -> None:
    """Thursday 19:00. The essay's Tuesday 16:00 to 17:00 is over and it was not finished, so its 60 min
    need a time again: the drawer says so, in the words the other screens use, and keeps its success icon
    for when nothing is waiting."""
    root = _reset(window, qapp)
    session = window.session
    essay = next(block for block in session.blocks if block.get("assignment_id") == "essay")
    session.add_block({**essay, "start": "16:00", "days": [1], "duration_min": 60})
    session.save()
    wait_until(qapp, lambda: not session.busy and session.pending_save is None)
    window._material_page.publish()
    _pump(qapp)
    assert _qml(root, "homeworkEmptyText").property("text") == "1 h still needs a time"
    assert _qml(root, "homeworkEmptyIcon").property("visible") is False
    session.add_block({**essay, "start": "20:00", "days": [3], "duration_min": 60})
    session.save()
    wait_until(qapp, lambda: not session.busy and session.pending_save is None)
    window._material_page.publish()
    _pump(qapp)
    assert _qml(root, "homeworkEmptyText").property("text") == "Everything has a time."
    assert _qml(root, "homeworkEmptyIcon").property("visible") is True


def test_the_drawer_says_missed_time_as_missed_in_a_week_that_is_over(qapp, window) -> None:
    """The essay's Tuesday 16:00 to 17:00 was not finished. On Thursday the drawer says the hour still needs
    a time. On Monday of the next week this week is over and the make-up time is planned from the next
    week, so the drawer names it as missed, with no success icon."""
    root = _reset(window, qapp)
    session = window.session
    essay = next(block for block in session.blocks if block.get("assignment_id") == "essay")
    session.add_block({**essay, "start": "16:00", "days": [1], "duration_min": 60})
    session.save()
    wait_until(qapp, lambda: not session.busy and session.pending_save is None)
    window._material_page.publish()
    _pump(qapp)
    assert _qml(root, "homeworkEmptyText").property("text") == "1 h still needs a time"
    thursday = CLOCK.now()
    try:
        CLOCK.set(datetime.fromisoformat(session.week_start) + timedelta(days=7, hours=10))
        window._material_page.publish()
        _pump(qapp)
        assert _qml(root, "homeworkEmptyText").property("text") == "History essay · 1 h missed"
        assert _qml(root, "homeworkEmptyIcon").property("visible") is False
    finally:
        CLOCK.set(thursday)


def test_the_drawer_says_a_pinned_session_that_passed_as_pinned_in_the_past_in_a_week_that_is_over(
    qapp, window
) -> None:
    """The essay's pinned Tuesday 16:00 to 17:00 was not finished. Its hour still needs a time, but in a week
    that is over the drawer names it as pinned in the past where an unpinned one reads missed."""
    root = _reset(window, qapp)
    session = window.session
    essay = next(block for block in session.blocks if block.get("assignment_id") == "essay")
    session.add_block({**essay, "start": "16:00", "days": [1], "duration_min": 60, "pinned": True})
    session.save()
    wait_until(qapp, lambda: not session.busy and session.pending_save is None)
    thursday = CLOCK.now()
    try:
        CLOCK.set(datetime.fromisoformat(session.week_start) + timedelta(days=7, hours=10))
        window._material_page.publish()
        _pump(qapp)
        assert _qml(root, "homeworkEmptyText").property("text") == "History essay · 1 h pinned, in the past"
        assert _qml(root, "homeworkEmptyIcon").property("visible") is False
    finally:
        CLOCK.set(thursday)


def test_plenty_of_time_is_never_due_within_24_hours() -> None:
    start = date(2026, 11, 2)
    moment = datetime(2026, 11, 5, 19, 0)
    soon = SimpleNamespace(due="2026-11-06T18:00", minutes=30)
    later = SimpleNamespace(due="2026-11-06T20:00", minutes=30)
    assert WeekBridge._tag_for(soon, start, moment) == SLACK_TAGS["tight"]
    assert WeekBridge._tag_for(later, start, moment) == SLACK_TAGS["ok"]


def test_an_all_day_due_is_tight_five_hours_before_midnight() -> None:
    start = date(2026, 11, 2)
    assert (
        WeekBridge._tag_for(
            SimpleNamespace(due="2026-11-06", minutes=30), start, datetime(2026, 11, 6, 19, 0)
        )
        == SLACK_TAGS["tight"]
    )
    assert (
        WeekBridge._tag_for(
            SimpleNamespace(due="2026-11-06T23:59", minutes=30), start, datetime(2026, 11, 6, 0, 0)
        )
        == SLACK_TAGS["ok"]
    )


def test_plenty_applies_after_this_weeks_sunday() -> None:
    start = date(2026, 11, 2)
    moment = datetime(2026, 11, 8, 19, 0)
    soon = SimpleNamespace(due="2026-11-09T18:00", minutes=30)
    later = SimpleNamespace(due="2026-11-09T20:00", minutes=30)
    assert WeekBridge._tag_for(soon, start, moment) == SLACK_TAGS["tight"]
    assert WeekBridge._tag_for(later, start, moment) == SLACK_TAGS["ok"]


def test_status_tags_say_plenty_is_tight_when_due_within_24_hours(qapp, window) -> None:
    root = _reset(window, qapp)
    friday = (_week_monday(window) + timedelta(days=4)).isoformat()
    _homework(window, "soon", "Due soon", 30, f"{friday}T18:00")
    _homework(window, "later", "Due later", 30, f"{friday}T20:00")
    settled(qapp, window)
    _pump(qapp)
    found = {}
    for card in _named(root, "homeworkCard"):
        title = next((str(item.property("text")) for item in _named(card, "homeworkTitle")), "")
        tag = next(
            (str(item.property("text")) for item in _named(card, "homeworkTag") if item.property("visible")),
            "",
        )
        if title:
            found[title] = tag
    assert found.get("Due soon") == "Tight"
    assert found.get("Due later") == "Plenty of time"


def test_status_tags_say_how_much_room_the_homework_has(qapp, window) -> None:
    """Clock is Thursday 19:00. Room is time until due minus the time the homework needs."""
    root = _reset(window, qapp)
    monday = _week_monday(window)
    thursday = (monday + timedelta(days=NOW_DAY)).isoformat()
    _homework(window, "cut", "Cut one", 60, f"{thursday}T21:00")  # 120 - 60 = 60 min: cutting it close
    _homework(window, "tight", "Tight one", 30, f"{thursday}T22:00")  # 180 - 30 = 150 min: tight
    _homework(window, "plenty", "Plenty one", 30, (monday + timedelta(days=6)).isoformat())
    settled(qapp, window)
    _pump(qapp)
    tags = {str(card_title.property("text")): "" for card_title in _named(root, "homeworkTitle")}
    assert set(tags) == {"Cut one", "Tight one", "Plenty one"}
    said = sorted(str(tag.property("text")) for tag in _named(root, "homeworkTag") if tag.property("visible"))
    assert said == ["Cutting it close", "Plenty of time", "Tight"]
    details = sorted(_repeater_texts(root, "homeworkRows", "homeworkDetail"))
    sunday = monday + timedelta(days=6)
    # A length keeps its unit on the same line (non-breaking space), so a narrow card never leaves "h" alone.
    assert details == sorted(
        [
            f"Due Thu {(monday + timedelta(days=NOW_DAY)).day} "
            f"{(monday + timedelta(days=NOW_DAY)).strftime('%b')}, 21:00 · 1\u00a0h",
            f"Due Thu {(monday + timedelta(days=NOW_DAY)).day} "
            f"{(monday + timedelta(days=NOW_DAY)).strftime('%b')}, 22:00 · 30\u00a0min",
            f"Due Sun {sunday.day} {sunday.strftime('%b')} · 30\u00a0min",
        ]
    )


def test_dragging_a_card_onto_the_grid_gives_it_the_time_under_the_pointer(qapp, window) -> None:
    root = _reset(window, qapp)
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    _homework(window, "sheet", "Math worksheet", 30, due)
    settled(qapp, window)
    _pump(qapp)
    card = _named(root, "homeworkCard")[0]
    grid = _qml(root, "weekScroller")
    hours_item = next(child for child in grid.childItems()[0].childItems() if child.property("width"))
    row = int(_bridge(window).property("hourRow"))
    gutter = int(_qml(root, "materialWeek").property("gutter"))
    day_width = float(_qml(root, "materialWeek").property("dayWidth"))
    friday = 4
    grid.setProperty("contentY", float(16 * row - 100))
    _pump(qapp)
    # Let go two pixels past 16:15 on Friday: in the default 5-minute step the nearest is 16:15, so
    # the card lands there, not on the hour (recheck M3: a 16:15 drop landed at 16:00).
    inside = hours_item.mapToScene(QPointF(gutter + friday * day_width + day_width / 2, 16.25 * row + 2))
    _drag(window, card, QPoint(int(inside.x()), int(inside.y())))
    wait_until(qapp, lambda: not window.session.busy and not window.session.dirty)
    placed = next(block for block in window.session.blocks if block.get("assignment_id") == "sheet")
    assert placed["start"] == "16:15"
    assert placed["days"] == [friday]
    _pump(qapp)
    assert _qml(root, "homeworkCount").property("text") == "0"
    assert _block_named(root, "Math worksheet") is not None
    assert "Math worksheet" in _snack(window)
    assert str(_qml(root, "materialSnackbar").property("actionText")).startswith("Undo ")


def test_a_drop_off_the_grid_changes_nothing(qapp, window) -> None:
    root = _reset(window, qapp)
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    _homework(window, "sheet", "Math worksheet", 30, due)
    settled(qapp, window)
    _pump(qapp)
    card = _named(root, "homeworkCard")[0]
    _drag(window, card, QPoint(_centre(root, card).x(), _centre(root, card).y() + 6))
    wait_until(qapp, lambda: not window.session.busy)
    still = next(block for block in window.session.blocks if block.get("assignment_id") == "sheet")
    assert not still.get("start")
    assert _qml(root, "homeworkCount").property("text") == "1"


def test_a_card_can_be_given_a_time_from_the_keyboard(qapp, window) -> None:
    root = _reset(window, qapp)
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    _homework(window, "sheet", "Math worksheet", 30, due)
    settled(qapp, window)
    _pump(qapp)
    card = _named(root, "homeworkCard")[0]
    assert card.property("activeFocusOnTab") is True
    card.forceActiveFocus()
    _pump(qapp)
    QTest.keyClick(quick_of(window), Qt.Key.Key_F10, Qt.KeyboardModifier.ShiftModifier)
    _pump(qapp)
    menu = _named(root, "cardMenu")[0]
    assert menu.property("open") is True
    QTest.keyClick(quick_of(window), Qt.Key.Key_Down)
    _pump(qapp)
    QTest.keyClick(quick_of(window), Qt.Key.Key_Return)
    wait_until(qapp, lambda: not window.session.busy and _qml(root, "homeworkCount").property("text") == "0")
    placed = next(block for block in window.session.blocks if block.get("assignment_id") == "sheet")
    assert placed.get("start")


def test_blocks_that_just_landed_are_marked_fresh_once(qapp, window, monkeypatch) -> None:
    # The mark lasts one second on the real clock, and a slow runner can take longer than that between
    # the block landing and the rows being read. This test is about which blocks are marked, not how long.
    monkeypatch.setattr(bridge_week, "FRESH_S", 3600.0)
    # A bridge built after the seed, as a sign-in builds it: the seed's own blocks are not new to it.
    window._drop_partial_material()
    root = _reset(window, qapp)
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    _homework(window, "sheet", "Math worksheet", 30, due)
    settled(qapp, window)
    _pump(qapp)
    _click(window, _qml(root, "planHomework"))
    wait_until(qapp, lambda: _snack(window).startswith("Placed") and not window.session.busy)
    _pump(qapp)
    rows = _bridge(window).property("week").property("blockRows")
    fresh = [row["title"] for row in rows if row["fresh"]]
    assert fresh == ["Math worksheet"]


def test_tabbing_through_homework_cards_keeps_the_focused_card_in_view(qapp, window) -> None:
    root = _reset(window, qapp)
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    for index in range(18):
        _homework(window, f"card-{index}", f"Card {index:02}", 30, due)
    _pump(qapp)
    cards = _named(root, "homeworkCard")
    assert len(cards) == 18
    scroller = _qml(root, "homeworkScroller")
    quick = quick_of(window)
    cards[0].forceActiveFocus()
    _pump(qapp)
    for card in cards:
        assert card.property("activeFocus") is True
        top = card.mapToScene(QPointF(0, 0)).y()
        bottom = card.mapToScene(QPointF(0, card.property("height"))).y()
        view_top = scroller.mapToScene(QPointF(0, 0)).y()
        view_bottom = scroller.mapToScene(QPointF(0, scroller.property("height"))).y()
        assert top >= view_top - 1, (card.property("title"), top, view_top)
        assert bottom <= view_bottom + 1, (card.property("title"), bottom, view_bottom)
        QTest.keyClick(quick, Qt.Key.Key_Tab)
        _pump(qapp)


@pytest.mark.parametrize(
    ("minutes", "said", "empty"),
    [
        # 60 - 5 = 55: Plan places 45 of it and the Math worksheet's 30 (two blocks); 10 minutes of the
        # essay have no session, so the notice names them and the drawer lists them.
        (
            5,
            "Placed 2 of 2. History essay still has 10 min with no time.",
            "History essay · 10 min with no time",
        ),
        # 60 - 15 = 45: Plan places all 45 and the 30. Nothing is missing, and the notice says so.
        (15, "Placed 2 of 2", "Everything has a time."),
    ],
)
def test_the_plan_notice_counts_what_the_plan_left(qapp, window, minutes: int, said: str, empty: str) -> None:
    """Material says the same as the plain look: blocks placed after the plan, and any homework with minutes
    that have no time, by name. Main said "Placed 2 of 3" here, counting the essay from the server's number
    of before the plan."""
    root = _reset(window, qapp)
    session = window.session
    essay = next(block for block in session.blocks if block.get("assignment_id") == "essay")
    essay["duration_min"] = minutes
    essay["pinned"] = True
    essay["start"] = "19:30"
    session._touch()
    session.save()
    settled(qapp, window)
    wait_until(qapp, lambda: session.assignments["essay"].get("unplanned_min") == 60 - minutes)
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    _homework(window, "sheet", "Math worksheet", 30, due)
    settled(qapp, window)
    _pump(qapp)

    _click(window, _qml(root, "planHomework"))
    wait_until(qapp, lambda: _snack(window).startswith("Placed") and not window.session.busy)
    _pump(qapp)

    assert _snack(window) == said
    assert _qml(root, "homeworkEmptyText").property("text") == empty
    kept = next(block for block in session.blocks if block.get("pinned"))
    assert (kept["duration_min"], kept["start"]) == (minutes, essay["start"])


def test_homework_card_footer_survives_page_switch_and_menu_places_from_keyboard(qapp, window) -> None:
    """Finding 13: footer visibility derives from card data (not child .visible) and card menu Place now
    works from the keyboard without adding an extra Tab stop inside each card."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    from desktop.tests.material_support import quick_of

    root = _reset(window, qapp)
    due = (_week_monday(window) + timedelta(days=6)).isoformat()
    _homework(window, "sheet", "Math worksheet", 30, due)
    settled(qapp, window)
    _pump(qapp)

    # Hide Week and return to it; the urgency tag must remain visible.
    _bridge(window).showPage("day")
    _pump(qapp, 10)
    _bridge(window).showPage("week")
    _pump(qapp, 10)

    tag = _named(root, "homeworkTag")[0]
    card = _named(root, "homeworkCard")[0]
    assert tag.property("visible") is True
    assert card.property("activeFocusOnTab") is True

    quick = quick_of(window)
    assert quick is not None
    card.forceActiveFocus()
    _pump(qapp)
    # The menu must place a block that starts without a time; assert that first
    # so the test cannot pass when the menu keys do nothing.
    assert not next(b for b in window.session.blocks if b.get("assignment_id") == "sheet").get("start")
    QTest.keyClick(quick, Qt.Key.Key_Menu)
    _pump(qapp, 10)
    QTest.keyClick(quick, Qt.Key.Key_Down)
    _pump(qapp)
    QTest.keyClick(quick, Qt.Key.Key_Return)
    wait_until(
        qapp,
        lambda: any(
            b.get("start") for b in window.session.blocks if b.get("assignment_id") == "sheet"
        ),
    )
    assert next(b for b in window.session.blocks if b.get("assignment_id") == "sheet").get("start")


NEXT_WEEK_QUESTION = "No time left this week. Place it next week?"
NO_ROOM_THIS_WEEK = "No free time this week for Math worksheet."
NO_ROOM_NEXT_WEEK = "No free time next week for Math worksheet either."
PLACED_NEXT_MONDAY = "Placed Math worksheet next week on Mon 17:00."
WEEK_CONFLICT = "This week changed in another window. Choose More > Reload this week, then try again."
SAVING_WAIT = "Saving your last change\u2026 Try Plan again in a moment."


def _ask(window) -> dict:
    return dict(_bridge(window).sheets.ask)


def _wait_for_question(window, qapp) -> dict:
    wait_until(qapp, lambda: _ask(window).get("body") == NEXT_WEEK_QUESTION)
    _pump(qapp)
    ask = _ask(window)
    assert ask.get("body") == NEXT_WEEK_QUESTION
    return ask


def _assert_question(ask: dict) -> None:
    assert ask.get("title") == "Place now"
    assert ask.get("body") == NEXT_WEEK_QUESTION
    answers = ask.get("answers") or []
    assert [answer.get("id") for answer in answers] == ["stay", "yes"]
    assert [answer.get("label") for answer in answers] == ["Cancel", "Place next week"]
    assert [answer.get("kind") for answer in answers] == ["text", "filled"]
    assert answers[0].get("default") is not True
    assert answers[1].get("default") is True


def _answer(window, qapp, choice: str) -> None:
    _bridge(window).sheets.answer(choice)
    wait_until(qapp, lambda: not _ask(window) and not window.session.busy)
    _pump(qapp)


def _escape(window, qapp) -> None:
    _bridge(window).sheets.escapeSheet()
    wait_until(qapp, lambda: not _ask(window) and not window.session.busy)
    _pump(qapp)


def _wait_saved(window, qapp) -> None:
    wait_until(qapp, lambda: not window.session.busy and window.session.pending_save is None)


def _stored_week(window, qapp, week_start: str) -> dict:
    """The saved week as GET /api/week gives it, revision included."""
    seen: list[dict] = []
    window.session.client.request(
        "GET", f"/api/week?week_start={week_start}", None, seen.append, lambda _error: None
    )
    wait_until(qapp, lambda: bool(seen))
    return seen[0]


def _fail_next_week_read(window, monkeypatch, next_start: str) -> list[str]:
    """Make the first read of next week fail as a lost server connection does; returns the paths tried."""
    tried: list[str] = []
    real = window.session.client.request
    failed = False

    def request(method, path, body, ok, error) -> None:
        nonlocal failed
        if not failed and method == "GET" and path == f"/api/week?week_start={next_start}":
            failed = True
            tried.append(path)
            error(SimpleNamespace(status=500, message="Server error"))
            return
        real(method, path, body, ok, error)

    monkeypatch.setattr(window.session.client, "request", request)
    return tried


def _sheet_blocks(blocks: list[dict]) -> list[dict]:
    return [block for block in blocks if block.get("assignment_id") == "sheet"]


def _next_week_start(window) -> str:
    return (_week_monday(window) + timedelta(days=7)).isoformat()


def _add_block_to_week(window, qapp, week_start: str, block: dict) -> None:
    session = window.session
    home = session.week_start
    wait_until(qapp, lambda: not session.busy)
    session.load_week(week_start)
    wait_until(qapp, lambda: not session.busy and session.week_start == week_start)
    if not any(item.get("id") == block.get("id") for item in session.blocks):
        session.add_block(block)
        session.save()
        wait_until(qapp, lambda: not session.busy and session.pending_save is None)
    if home != week_start:
        session.load_week(home)
        wait_until(qapp, lambda: not session.busy and session.week_start == home)
    window._material_page.publish()
    _pump(qapp)


def _put_school_in_next_week(window, qapp) -> None:
    school = next(block for block in window.session.blocks if block["id"] == "school")
    _add_block_to_week(window, qapp, _next_week_start(window), dict(school))


def _show_week_from(window, qapp, first_weekday: int) -> str:
    session = window.session
    session.first_weekday = first_weekday
    session.follow_first_weekday(first_weekday)
    wanted = session.shown_week_of(session.today_iso())
    wait_until(qapp, lambda: not session.busy)
    if session.week_start != wanted:
        session.load_week(wanted)
    wait_until(qapp, lambda: not session.busy and session.week_start == wanted)
    window._material_page.publish()
    _pump(qapp)
    return wanted


def _ask_sheet_next_week(window, qapp, root) -> tuple[str, str, str]:
    """Set up Place now's question for the worksheet and leave it open: the block, its week and next
    week's start."""
    monday = _week_monday(window)
    next_start = (monday + timedelta(days=7)).isoformat()
    _put_school_in_next_week(window, qapp)
    _homework(window, "sheet", "Math worksheet", 60, (monday + timedelta(days=9)).isoformat())
    settled(qapp, window)
    _pump(qapp)
    assert _qml(root, "homeworkCount").property("text") == "1"
    _bridge(window).week.planOne("sheet")
    _assert_question(_wait_for_question(window, qapp))
    wait_until(qapp, lambda: not window.session.busy)
    return _homework_block(window, "sheet")["id"], window.session.week_start, next_start


def _place_sheet_next_week(window, qapp, root) -> tuple[date, str]:
    monday = _week_monday(window)
    _block_id, _asked_week, next_start = _ask_sheet_next_week(window, qapp, root)
    _answer(window, qapp, "yes")
    wait_until(qapp, lambda: _snack(window) == PLACED_NEXT_MONDAY and not window.session.busy)
    _wait_saved(window, qapp)
    _pump(qapp)
    return monday, next_start


def test_place_now_with_no_room_this_week_asks_about_next_week(qapp, window) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    try:
        monday = _week_monday(window)
        next_start = (monday + timedelta(days=7)).isoformat()
        _homework(
            window, "sheet", "Math worksheet", 60, (monday + timedelta(days=9)).isoformat()
        )
        settled(qapp, window)
        _pump(qapp)
        assert _qml(root, "homeworkCount").property("text") == "1"
        this_before = [dict(block) for block in window.session.blocks]
        next_before = _stored_week(window, qapp, next_start)
        said_before = _snack(window)
        undo_before = list(window.session._undo)

        _bridge(window).week.planOne("sheet")
        _assert_question(_wait_for_question(window, qapp))

        assert window.session._undo == undo_before
        assert not window.session.dirty
        assert [dict(block) for block in window.session.blocks] == this_before
        assert _stored_week(window, qapp, next_start) == next_before
        assert _snack(window) == said_before
        assert _qml(root, "homeworkCount").property("text") == "1"
        assert not _homework_block(window, "sheet").get("start")
    finally:
        _with_study_hours(window, qapp, hours or [])


def test_yes_places_it_next_week_and_the_screen_stays(qapp, window) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    try:
        monday, next_start = _place_sheet_next_week(window, qapp, root)

        assert _snack(window) == PLACED_NEXT_MONDAY
        assert str(_bridge(window).property("snackAction")) == "UNDO"
        assert window.session.week_start == monday.isoformat()
        assert not _sheet_blocks(window.session.blocks)
        stored = _stored_week(window, qapp, next_start)
        placed = _sheet_blocks(stored["blocks"])
        assert len(placed) == 1
        block = placed[0]
        assert block["days"] == [0]
        assert block["start"] == "17:00"
        assert block["duration_min"] == 60
        assert "prefer_earliest" not in block
        assert not block.get("pinned")
        assert any(item["id"] == "school" for item in stored["blocks"])
        assert _qml(root, "homeworkCount").property("text") == "0"

        _bridge(window).week.next()
        wait_until(
            qapp,
            lambda: not window.session.busy and window.session.week_start == next_start,
        )
        _pump(qapp)
        assert "Math worksheet" in _repeater_texts(root, "weekBlocks", "title")
    finally:
        _with_study_hours(window, qapp, hours or [])


def test_next_week_full_too_says_so_and_places_nothing(qapp, window) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [NOW_DAY], "start": "20:00", "end": "20:30"}]
    )
    try:
        monday = _week_monday(window)
        next_start = (monday + timedelta(days=7)).isoformat()
        _homework(
            window, "sheet", "Math worksheet", 60, (monday + timedelta(days=9)).isoformat()
        )
        settled(qapp, window)
        _pump(qapp)
        assert _qml(root, "homeworkCount").property("text") == "1"
        this_before = _stored_week(window, qapp, monday.isoformat())
        next_before = _stored_week(window, qapp, next_start)

        _bridge(window).week.planOne("sheet")
        _assert_question(_wait_for_question(window, qapp))
        _answer(window, qapp, "yes")
        wait_until(qapp, lambda: _snack(window) == NO_ROOM_NEXT_WEEK and not window.session.busy)
        _pump(qapp)

        assert _snack(window) == NO_ROOM_NEXT_WEEK
        assert str(_bridge(window).property("snackAction")) == ""
        assert _stored_week(window, qapp, monday.isoformat()) == this_before
        assert _stored_week(window, qapp, next_start) == next_before
        assert _qml(root, "homeworkCount").property("text") == "1"
        assert not _homework_block(window, "sheet").get("start")
    finally:
        _with_study_hours(window, qapp, hours or [])


def test_cancel_leaves_both_weeks_alone(qapp, window) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    try:
        monday = _week_monday(window)
        next_start = (monday + timedelta(days=7)).isoformat()
        _homework(
            window, "sheet", "Math worksheet", 60, (monday + timedelta(days=9)).isoformat()
        )
        settled(qapp, window)
        _pump(qapp)
        this_before = [dict(block) for block in window.session.blocks]
        next_before = _stored_week(window, qapp, next_start)

        for leave in ("stay", "escape"):
            assert _qml(root, "homeworkCount").property("text") == "1"
            _bridge(window).week.planOne("sheet")
            _assert_question(_wait_for_question(window, qapp))
            if leave == "stay":
                _answer(window, qapp, "stay")
            else:
                _escape(window, qapp)
            _pump(qapp, 6)
            assert [dict(block) for block in window.session.blocks] == this_before
            assert _stored_week(window, qapp, next_start) == next_before
            assert "No free time" not in _snack(window)
            assert not _snack(window).startswith("Placed")
    finally:
        _with_study_hours(window, qapp, hours or [])


def test_a_failed_read_of_next_week_says_an_error_and_leaves_both_weeks_alone(
    qapp, window, monkeypatch
) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    try:
        _block_id, asked_week, next_start = _ask_sheet_next_week(window, qapp, root)
        this_before = [dict(block) for block in window.session.blocks]
        this_stored_before = _stored_week(window, qapp, asked_week)
        next_before = _stored_week(window, qapp, next_start)
        undo_before = window.session.can_undo()
        tried = _fail_next_week_read(window, monkeypatch, next_start)

        _bridge(window).sheets.answer("yes")
        wait_until(qapp, lambda: not _ask(window) and not window.session.busy)
        _pump(qapp)

        assert tried == [f"/api/week?week_start={next_start}"]
        assert _snack(window) != ""
        assert not _snack(window).startswith("Placed")
        assert str(_bridge(window).property("snackAction")) == ""
        assert not window.session.planning
        assert window.session.pending_save is None
        assert not window.session.dirty
        assert window.session.can_undo() == undo_before
        assert [dict(block) for block in window.session.blocks] == this_before
        assert _stored_week(window, qapp, asked_week) == this_stored_before
        assert _stored_week(window, qapp, next_start) == next_before
    finally:
        _with_study_hours(window, qapp, hours or [])


@pytest.mark.parametrize(
    "change", ["open week", "revision", "block deleted", "save in flight", "busy", "unsaved edit"]
)
def test_yes_refuses_and_writes_nothing_when_the_week_changed(qapp, window, change: str) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    try:
        block_id, asked_week, next_start = _ask_sheet_next_week(window, qapp, root)
        this_before = [dict(block) for block in window.session.blocks]
        this_stored_before = _stored_week(window, qapp, asked_week)
        next_before = _stored_week(window, qapp, next_start)
        undo_before = window.session.can_undo()

        if change == "open week":
            window.session.week_start = (
                date.fromisoformat(asked_week) - timedelta(days=7)
            ).isoformat()
            expected = WEEK_CONFLICT
        elif change == "revision":
            window.session.revision = window.session.revision + 1
            expected = WEEK_CONFLICT
        elif change == "block deleted":
            window.session.delete_block(block_id)
            window.session.save()
            _wait_saved(window, qapp)
            this_before = [dict(block) for block in window.session.blocks]
            this_stored_before = _stored_week(window, qapp, asked_week)
            next_before = _stored_week(window, qapp, next_start)
            undo_before = window.session.can_undo()
            expected = WEEK_CONFLICT
        elif change == "unsaved edit":
            window.session.dirty = True
            expected = SAVING_WAIT
        elif change == "save in flight":
            window.session.pending_save = {"weeks": []}
            expected = SAVING_WAIT
        else:
            # A request that is not a plan, as a background reload of the week is.
            window.session._begin()
            expected = SAVING_WAIT

        ticket_before = window.session._ticket
        _bridge(window).sheets.answer("yes")

        # Read before any event runs: the faked states below are not real ones to act on.
        assert window.session._ticket == ticket_before
        assert window.session.busy is (change == "busy")
        assert _snack(window) == expected
        assert str(_bridge(window).property("snackAction")) == ""
        window.session.pending_save = None
        window.session.dirty = False
        window.session.busy = False
        wait_until(qapp, lambda: not _ask(window))
        _pump(qapp, 6)

        assert [dict(block) for block in window.session.blocks] == this_before
        assert _stored_week(window, qapp, asked_week) == this_stored_before
        assert _stored_week(window, qapp, next_start) == next_before
        assert window.session.can_undo() == undo_before
    finally:
        window.session.pending_save = None
        window.session.busy = False
        window.session.dirty = False
        _with_study_hours(window, qapp, hours or [])


def test_a_session_deleted_while_next_week_is_solved_stays_deleted(
    qapp, window, monkeypatch
) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    try:
        block_id, _asked_week, next_start = _ask_sheet_next_week(window, qapp, root)
        next_before = _stored_week(window, qapp, next_start)
        real = window.session.client.request
        deleted: list[str] = []

        def request(method, path, body, ok, error) -> None:
            def late(data) -> None:
                window.session.delete_block(block_id)
                deleted.append(block_id)
                ok(data)

            solving = method == "POST" and path == "/api/solve"
            real(method, path, body, late if solving else ok, error)

        monkeypatch.setattr(window.session.client, "request", request)
        _bridge(window).sheets.answer("yes")
        wait_until(qapp, lambda: bool(deleted) and not window.session.busy)
        _pump(qapp, 6)

        assert _snack(window) == WEEK_CONFLICT
        assert not _sheet_blocks(window.session.blocks)
        assert _stored_week(window, qapp, next_start) == next_before
    finally:
        _with_study_hours(window, qapp, hours or [])


def test_due_this_week_is_not_offered_next_week(qapp, window) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [NOW_DAY], "start": "20:00", "end": "20:30"}]
    )
    try:
        _homework(
            window,
            "sheet",
            "Math worksheet",
            60,
            (_week_monday(window) + timedelta(days=6)).isoformat(),
        )
        settled(qapp, window)
        _pump(qapp)

        _bridge(window).week.planOne("sheet")
        wait_until(qapp, lambda: _snack(window) == NO_ROOM_THIS_WEEK and not window.session.busy)
        _pump(qapp)

        assert _ask(window) == {}
        assert _snack(window) == NO_ROOM_THIS_WEEK
        assert str(_bridge(window).property("snackAction")) == ""
        assert _qml(root, "homeworkCount").property("text") == "1"
        assert not _homework_block(window, "sheet").get("start")
    finally:
        _with_study_hours(window, qapp, hours or [])


def test_undo_after_placing_next_week_restores_both_weeks(qapp, window) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    try:
        _monday, next_start = _place_sheet_next_week(window, qapp, root)

        _press(window, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
        _waiting_again(window, qapp, root, "sheet")
        _wait_saved(window, qapp)
        assert _snack(window).startswith("Undid")
        after_undo = _stored_week(window, qapp, next_start)
        assert not _sheet_blocks(after_undo["blocks"])
        assert any(item["id"] == "school" for item in after_undo["blocks"])

        _press(
            window,
            Qt.Key.Key_Z,
            Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier,
        )
        wait_until(
            qapp,
            lambda: not window.session.busy
            and _qml(root, "homeworkCount").property("text") == "0",
        )
        _wait_saved(window, qapp)
        _pump(qapp)
        after_redo = _stored_week(window, qapp, next_start)
        placed = _sheet_blocks(after_redo["blocks"])
        assert len(placed) == 1
        assert (placed[0]["days"], placed[0]["start"]) == ([0], "17:00")
    finally:
        _with_study_hours(window, qapp, hours or [])


def test_focus_splitting_places_the_chunks_and_one_undo_removes_them(qapp, window) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    before_prefs = dict(window.session.preferences or {})
    try:
        saved: list[bool] = []
        window.session.save_preferences(
            {
                "auto_split_pomodoro": True,
                "timer_work_min": 30,
                "timer_break_min": 15,
                "timer_long_break_min": 30,
                "timer_long_break_every": 4,
            },
            then=saved.append,
        )
        wait_until(qapp, lambda: bool(saved) and not window.session.busy)
        assert saved == [True]
        _block_id, _asked_week, next_start = _ask_sheet_next_week(window, qapp, root)
        _answer(window, qapp, "yes")

        split_words = PLACED_NEXT_MONDAY + " Split 1 into focus sessions and breaks."
        wait_until(qapp, lambda: _snack(window) == split_words and not window.session.busy)
        _wait_saved(window, qapp)
        _pump(qapp)

        assert _snack(window) == split_words
        assert str(_bridge(window).property("snackAction")) == "UNDO"
        stored = _stored_week(window, qapp, next_start)
        chunks = [block for block in stored["blocks"] if block.get("pomodoro_role")]
        assert sorted(block["pomodoro_role"] for block in chunks) == ["break", "work", "work"]
        work = [block for block in chunks if block["pomodoro_role"] == "work"]
        work.sort(key=lambda block: block["start"])
        assert [block["duration_min"] for block in work] == [30, 30]
        assert [block["start"] for block in work] == ["17:00", "17:45"]
        assert [block["days"] for block in work] == [[0], [0]]
        breaks = [block for block in chunks if block["pomodoro_role"] == "break"]
        assert [block["duration_min"] for block in breaks] == [15]

        _press(window, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
        _waiting_again(window, qapp, root, "sheet")
        _wait_saved(window, qapp)
        assert _snack(window).startswith("Undid")
        after = _stored_week(window, qapp, next_start)
        assert not [block for block in after["blocks"] if block.get("pomodoro_role")]
        assert not _sheet_blocks(after["blocks"])
        assert any(item["id"] == "school" for item in after["blocks"])
    finally:
        window.session.preferences = before_prefs
        _with_study_hours(window, qapp, hours or [])


def test_on_a_weekend_place_now_offers_next_week(qapp, window) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    thursday = CLOCK.now()
    try:
        monday = _week_monday(window)
        CLOCK.set(datetime.fromisoformat(monday.isoformat()) + timedelta(days=5, hours=10))
        window._material_page.publish()
        _pump(qapp)

        _place_sheet_next_week(window, qapp, root)

        assert _snack(window) == PLACED_NEXT_MONDAY
        assert window.session.week_start == monday.isoformat()
        stored = _stored_week(window, qapp, (monday + timedelta(days=7)).isoformat())
        placed = _sheet_blocks(stored["blocks"])
        assert len(placed) == 1
        assert (placed[0]["days"], placed[0]["start"]) == ([0], "17:00")
    finally:
        CLOCK.set(thursday)
        _with_study_hours(window, qapp, hours or [])


@pytest.mark.parametrize("offset", [-7, 7], ids=["past", "future"])
def test_a_past_or_future_week_never_offers_next_week(qapp, window, offset: int) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "20:00", "end": "20:30"}]
    )
    try:
        session = window.session
        target = (date.fromisoformat(session.week_start) + timedelta(days=offset)).isoformat()
        session.load_week(target)
        wait_until(qapp, lambda: not session.busy and session.week_start == target)
        _homework(
            window,
            "sheet",
            "Math worksheet",
            60,
            (date.fromisoformat(target) + timedelta(days=21)).isoformat(),
        )
        session.add_block(
            {**_homework_block(window, "sheet"), "days": [0, 1, 2, 3, 4, 5, 6]}
        )
        session.save()
        _wait_saved(window, qapp)
        settled(qapp, window)
        _pump(qapp)
        assert _qml(root, "homeworkCount").property("text") == "1"

        _bridge(window).week.planOne("sheet")
        wait_until(qapp, lambda: not session.busy and _snack(window) != "")
        _pump(qapp, 6)

        assert _ask(window) == {}
        if offset < 0:
            assert _snack(window) == (
                "That week is over. Open this week or a later one, then plan again."
            )
            assert not _homework_block(window, "sheet").get("start")
        else:
            assert _snack(window) == NO_ROOM_THIS_WEEK
            assert not _homework_block(window, "sheet").get("start")
    finally:
        _with_study_hours(window, qapp, hours or [])


def test_last_night_of_the_week_offers_next_week(qapp, window) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    thursday = CLOCK.now()
    try:
        monday = _week_monday(window)
        CLOCK.set(
            datetime.fromisoformat(monday.isoformat())
            + timedelta(days=6, hours=23, minutes=50)
        )
        window._material_page.publish()
        _pump(qapp)
        _homework(
            window, "sheet", "Math worksheet", 60, (monday + timedelta(days=9)).isoformat()
        )
        settled(qapp, window)
        _pump(qapp)

        _bridge(window).week.planOne("sheet")
        _assert_question(_wait_for_question(window, qapp))
        _escape(window, qapp)
        _pump(qapp, 6)

        assert "That week is over" not in _snack(window)
        assert not _snack(window).startswith("Placed")
        assert not _homework_block(window, "sheet").get("start")
        assert _qml(root, "homeworkCount").property("text") == "1"
    finally:
        CLOCK.set(thursday)
        _with_study_hours(window, qapp, hours or [])


def test_yes_on_the_last_night_of_the_week_places_it_next_week(qapp, window) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    thursday = CLOCK.now()
    try:
        monday = _week_monday(window)
        CLOCK.set(
            datetime.fromisoformat(monday.isoformat())
            + timedelta(days=6, hours=23, minutes=50)
        )
        window._material_page.publish()
        _pump(qapp)

        _place_sheet_next_week(window, qapp, root)

        assert _snack(window) == PLACED_NEXT_MONDAY
        assert str(_bridge(window).property("snackAction")) == "UNDO"
        assert window.session.week_start == monday.isoformat()
        stored = _stored_week(window, qapp, (monday + timedelta(days=7)).isoformat())
        placed = _sheet_blocks(stored["blocks"])
        assert len(placed) == 1
        assert (placed[0]["days"], placed[0]["start"]) == ([0], "17:00")
    finally:
        CLOCK.set(thursday)
        _with_study_hours(window, qapp, hours or [])


@pytest.mark.parametrize("pinned", [False, True], ids=["unpinned", "pinned"])
def test_a_missed_session_keeps_its_time_until_yes(qapp, window, pinned: bool) -> None:
    root = _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    try:
        _homework(
            window,
            "sheet",
            "Math worksheet",
            60,
            (_week_monday(window) + timedelta(days=9)).isoformat(),
        )
        settled(qapp, window)
        block = _homework_block(window, "sheet")
        block.update({"start": "16:00", "days": [1], "duration_min": 60})
        if pinned:
            block["pinned"] = True
        window.session.save()
        wait_until(qapp, lambda: not window.session.busy and window.session.pending_save is None)
        window._material_page.publish()
        _pump(qapp)
        count_before = _qml(root, "homeworkCount").property("text")
        said_before = _snack(window)

        _bridge(window).week.planOne("sheet")
        _assert_question(_wait_for_question(window, qapp))
        assert _qml(root, "homeworkCount").property("text") == count_before

        kept = _homework_block(window, "sheet")
        assert (kept["days"], kept["start"]) == ([1], "16:00")
        assert bool(kept.get("pinned")) is pinned

        _answer(window, qapp, "stay")
        _pump(qapp, 6)
        kept = _homework_block(window, "sheet")
        assert (kept["days"], kept["start"]) == ([1], "16:00")
        assert bool(kept.get("pinned")) is pinned
        assert _snack(window) == said_before
    finally:
        _with_study_hours(window, qapp, hours or [])


def test_a_pinned_missed_session_stays_and_next_week_gets_a_copy(qapp, window) -> None:
    _reset(window, qapp)
    hours = _with_study_hours(
        window, qapp, [{"days": [0], "start": "17:00", "end": "21:00"}]
    )
    try:
        monday = _week_monday(window)
        next_start = (monday + timedelta(days=7)).isoformat()
        _homework(
            window, "sheet", "Math worksheet", 60, (monday + timedelta(days=9)).isoformat()
        )
        settled(qapp, window)
        block = _homework_block(window, "sheet")
        block.update({"start": "16:00", "days": [1], "duration_min": 60, "pinned": True})
        window.session.save()
        _wait_saved(window, qapp)
        window._material_page.publish()
        _pump(qapp)
        this_before = _stored_week(window, qapp, monday.isoformat())["blocks"]
        next_before = _stored_week(window, qapp, next_start)["blocks"]

        _bridge(window).week.planOne("sheet")
        _assert_question(_wait_for_question(window, qapp))
        _answer(window, qapp, "yes")
        wait_until(qapp, lambda: _snack(window) == PLACED_NEXT_MONDAY and not window.session.busy)
        _wait_saved(window, qapp)
        _pump(qapp)

        assert str(_bridge(window).property("snackAction")) == "UNDO"
        assert _stored_week(window, qapp, monday.isoformat())["blocks"] == this_before
        copies = _sheet_blocks(_stored_week(window, qapp, next_start)["blocks"])
        assert len(copies) == 1
        assert (copies[0]["days"], copies[0]["start"]) == ([0], "17:00")
        assert copies[0]["id"] != _sheet_blocks(this_before)[0]["id"]
        assert not copies[0].get("pinned")

        _press(window, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
        wait_until(
            qapp,
            lambda: not window.session.busy and _snack(window).startswith("Undid"),
        )
        _wait_saved(window, qapp)
        _pump(qapp)
        assert _stored_week(window, qapp, next_start)["blocks"] == next_before
        assert _stored_week(window, qapp, monday.isoformat())["blocks"] == this_before
    finally:
        _with_study_hours(window, qapp, hours or [])


def test_a_week_from_another_first_day_saves_both_weeks_without_doubling(qapp, window) -> None:
    root = _reset(window, qapp)
    hours: list[dict] | None = None
    try:
        shown = _show_week_from(window, qapp, 2)
        shown_date = date.fromisoformat(shown)
        next_date = shown_date + timedelta(days=7)
        next_start = next_date.isoformat()
        shared_monday = (next_date - timedelta(days=next_date.weekday())).isoformat()

        hours = _with_study_hours(
            window, qapp, [{"days": [2], "start": "17:00", "end": "21:00"}]
        )
        _put_school_in_next_week(window, qapp)
        # Changing the first day reads the account's preferences again, without _reset's local clock.
        _pref(window, clock_24h=True)
        window._material_page.publish()
        _homework(window, "sheet", "Math worksheet", 60, next_start)
        settled(qapp, window)
        _pump(qapp)
        assert _qml(root, "homeworkCount").property("text") == "1"

        _bridge(window).week.planOne("sheet")
        _assert_question(_wait_for_question(window, qapp))
        _answer(window, qapp, "yes")
        placed_words = "Placed Math worksheet next week on Wed 17:00."
        wait_until(qapp, lambda: _snack(window) == placed_words and not window.session.busy)
        _wait_saved(window, qapp)
        _pump(qapp)

        assert _snack(window) == placed_words
        assert str(_bridge(window).property("snackAction")) == "UNDO"
        assert window.session.week_start == shown
        assert window.session.conflict is False
        assert window.session.pending_save is None
        assert not _sheet_blocks(window.session.blocks)
        shared = _stored_week(window, qapp, shared_monday)
        placed = _sheet_blocks(shared["blocks"])
        assert len(placed) == 1
        assert placed[0]["start"] == "17:00"
        assert placed[0]["duration_min"] == 60
        assert "prefer_earliest" not in placed[0]
        assert any(item["id"] == "school" for item in shared["blocks"])

        _press(window, Qt.Key.Key_Z, Qt.KeyboardModifier.ControlModifier)
        _waiting_again(window, qapp, root, "sheet")
        _wait_saved(window, qapp)
        assert _snack(window).startswith("Undid")
        after_undo = _stored_week(window, qapp, shared_monday)
        assert not _sheet_blocks(after_undo["blocks"])
        assert any(item["id"] == "school" for item in after_undo["blocks"])

        _press(
            window,
            Qt.Key.Key_Z,
            Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier,
        )
        wait_until(
            qapp,
            lambda: not window.session.busy
            and _qml(root, "homeworkCount").property("text") == "0",
        )
        _wait_saved(window, qapp)
        _pump(qapp)
        after_redo = _stored_week(window, qapp, shared_monday)
        placed = _sheet_blocks(after_redo["blocks"])
        assert len(placed) == 1
        assert placed[0]["start"] == "17:00"
        assert placed[0]["duration_min"] == 60
    finally:
        if hours is not None:
            _with_study_hours(window, qapp, hours or [])
        _show_week_from(window, qapp, 0)


def test_a_waiting_session_in_the_shared_stored_week_moves_once_on_a_wednesday_start(
    qapp, window
) -> None:
    _reset(window, qapp)
    hours: list[dict] | None = None
    try:
        shown = _show_week_from(window, qapp, 2)
        next_date = date.fromisoformat(shown) + timedelta(days=7)
        shared_monday = (next_date - timedelta(days=next_date.weekday())).isoformat()

        hours = _with_study_hours(
            window, qapp, [{"days": [2], "start": "17:00", "end": "21:00"}]
        )

        # A waiting session stored in the shared Monday week, as a Monday-start week or the phone
        # leaves it, has days on both sides of the seam.
        session = window.session
        session.first_weekday = 0
        session.follow_first_weekday(0)
        _pump(qapp, 10)
        wait_until(qapp, lambda: not session.busy)
        session.load_week(shared_monday)
        wait_until(qapp, lambda: not session.busy and session.week_start == shared_monday)
        _homework(
            window,
            "sheet",
            "Math worksheet",
            60,
            (next_date + timedelta(days=14)).isoformat(),
        )
        session.add_block(
            {**_homework_block(window, "sheet"), "days": [0, 1, 2, 3, 4, 5, 6]}
        )
        session.save()
        _wait_saved(window, qapp)
        assert session.week_start == shared_monday

        _show_week_from(window, qapp, 2)
        _pref(window, clock_24h=True)
        window._material_page.publish()
        _pump(qapp)
        waiting = _homework_block(window, "sheet")
        assert not waiting.get("start")
        waiting_id = waiting["id"]

        _bridge(window).week.planOne("sheet")
        _assert_question(_wait_for_question(window, qapp))
        _answer(window, qapp, "yes")
        placed_words = "Placed Math worksheet next week on Wed 17:00."
        wait_until(qapp, lambda: _snack(window) == placed_words and not window.session.busy)
        _wait_saved(window, qapp)
        _pump(qapp)

        shared = _stored_week(window, qapp, shared_monday)
        placed = _sheet_blocks(shared["blocks"])
        assert len(placed) == 1
        assert placed[0]["id"] == waiting_id
        assert placed[0]["start"] == "17:00"
        assert placed[0]["duration_min"] == 60
        assert not _sheet_blocks(window.session.blocks)
    finally:
        if hours is not None:
            _with_study_hours(window, qapp, hours or [])
        _show_week_from(window, qapp, 0)
