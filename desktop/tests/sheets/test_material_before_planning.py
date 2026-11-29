"""Plan with homework left over asks "Before planning" on Material's own prompt, with the Widgets words and
answers, and no Widgets sheet opens over it."""

# ruff: noqa: F811  (pytest fixtures imported by name)
from __future__ import annotations

import pytest

pytest.importorskip("PySide6")

from desktop.native.window import NativeWindow
from desktop.tests.light_app import window  # noqa: F401
from desktop.tests.material_support import show_material
from desktop.tests.sheets.support_material_sheets import click, find
from desktop.tests.window_support import qapp  # noqa: F401

LEFT = [
    {"id": "late", "title": "Essay", "left_over_state": "overdue"},
    {"id": "carry", "title": "Math", "left_over_state": "carried"},
]


def _asked(qapp, window: NativeWindow, monkeypatch):
    root = show_material(qapp, window)
    monkeypatch.setattr(window, "_unfinished_items", lambda: LEFT)
    said: list[tuple[str, list[str]]] = []
    monkeypatch.setattr(
        window.session, "plan_left", lambda ids, **kwargs: said.append(("plan", list(ids), kwargs))
    )
    monkeypatch.setattr(window.session, "did_these", lambda ids: said.append(("did", list(ids))))
    window._material_page.bridge.plan()
    return root, said


def test_the_question_uses_the_widgets_words_and_answers(qapp, window, monkeypatch) -> None:
    root, said = _asked(qapp, window, monkeypatch)
    ask = window._material_page.bridge.sheets.ask
    assert ask["title"] == "Before planning"
    assert ask["body"] == "1 overdue, 1 left from last week"
    cards = [(card["title"], card["line"]) for card in ask["cards"]]
    assert cards == [
        ("Plan into this week", "Give them times this week."),
        ("Mark as finished", "You already did them. They leave the list."),
        ("Not now", "They stay on the list, and you won't be asked again this week."),
    ]
    assert find(root, "sheetPrompt").property("visible")
    picked = find(root, "prompt_card_plan").property("picked")
    assert picked is True, "Plan into this week is picked first"
    assert find(root, "prompt_card_not").property("picked") is False
    assert said == []


def test_a_student_who_drags_homework_in_themselves_starts_on_not_now(qapp, window, monkeypatch) -> None:
    # Jonathan, 2026-11-29: "I'll drag it onto the calendar myself" starts the question on Not now.
    window.session.preferences = {**(window.session.preferences or {}), "planning_style": "manual"}
    root, said = _asked(qapp, window, monkeypatch)
    assert find(root, "prompt_card_not").property("picked") is True
    assert find(root, "prompt_card_plan").property("picked") is False
    assert said == []


@pytest.mark.parametrize(
    ("button", "expected"),
    [
        # Plan into this week plans the rest of the week too, so Plan's other homework gets its times.
        ("prompt_card_plan", [("plan", ["late", "carry"], {"everything": False, "with_rest": True})]),
        ("prompt_card_did", [("did", ["late", "carry"])]),
    ],
)
def test_the_answers_do_what_the_widgets_sheet_did(qapp, window, monkeypatch, button, expected) -> None:
    root, said = _asked(qapp, window, monkeypatch)
    click(window, find(root, button))
    click(window, find(root, "prompt_confirm"))
    assert said == expected
    assert not window._material_page.bridge.sheets.ask


def test_replan_all_my_homework_asks_the_same_question_and_keeps_replanning(
    qapp, window, monkeypatch
) -> None:
    root = show_material(qapp, window)
    monkeypatch.setattr(window, "_unfinished_items", lambda: LEFT)
    said: list[tuple[list[str], dict]] = []
    monkeypatch.setattr(
        window.session, "plan_left", lambda ids, **kwargs: said.append((list(ids), kwargs))
    )
    window._plan_with_left_over(everything=True)
    click(window, find(root, "prompt_card_plan"))
    click(window, find(root, "prompt_confirm"))
    assert said == [(["late", "carry"], {"everything": True, "with_rest": True})]


@pytest.mark.parametrize("how", ["not", "cancel", "esc"])
def test_not_now_cancel_and_escape_do_not_ask_again_this_week(qapp, window, monkeypatch, how) -> None:
    root, said = _asked(qapp, window, monkeypatch)
    window.session.plan_asked_week = None
    if how == "not":
        click(window, find(root, "prompt_card_not"))
        click(window, find(root, "prompt_confirm"))
    elif how == "cancel":
        click(window, find(root, "prompt_stay"))
    else:
        window._material_page.bridge.sheets.closeSheet()
    assert said == []
    assert window.session.plan_asked_week == window.session.week_start


def test_not_now_says_nothing_was_planned(qapp, window, monkeypatch) -> None:
    root, said = _asked(qapp, window, monkeypatch)
    click(window, find(root, "prompt_card_not"))
    click(window, find(root, "prompt_confirm"))
    assert said == []
    snack = window._material_page.bridge
    assert snack.snackText == "Nothing planned. Your homework is still in the side panel."


@pytest.mark.parametrize("how", ["did", "not", "cancel", "esc"])
def test_the_question_comes_once_a_week_whatever_the_answer(qapp, window, monkeypatch, how) -> None:
    root, _said = _asked(qapp, window, monkeypatch)
    if how == "cancel":
        click(window, find(root, "prompt_stay"))
    elif how == "esc":
        window._material_page.bridge.sheets.closeSheet()
    else:
        click(window, find(root, f"prompt_card_{how}"))
        click(window, find(root, "prompt_confirm"))
    planned: list[bool] = []
    monkeypatch.setattr(
        window.session, "solve", lambda **kwargs: planned.append(kwargs.get("everything", False))
    )
    window._plan_with_left_over()
    assert not window._material_page.bridge.sheets.ask, "Plan goes straight on once the week was asked"
    assert planned == [False]
    # Another week is a new question.
    window.session.plan_asked_week = "1999-01-04"
    window._plan_with_left_over()
    assert window._material_page.bridge.sheets.ask


def test_plan_into_this_week_counts_as_asked_only_once_it_ran(qapp, window, monkeypatch) -> None:
    root = show_material(qapp, window)
    monkeypatch.setattr(window, "_unfinished_items", lambda: LEFT)
    planned: list[dict] = []
    monkeypatch.setattr(window.session, "solve", lambda **kwargs: planned.append(kwargs))
    window.session.plan_asked_week = None
    # Every sentence the session says, in order: a real save finishing in the background may say "Saved."
    # afterwards, so the last message alone can't show what Plan said.
    said: list[str] = []
    window.session.status.connect(said.append)
    # A save is still running: Plan into this week is turned away and says so.
    window.session.pending_save = {"weeks": [], "assignments": [], "operation_id": "still-saving"}
    window._plan_with_left_over()
    click(window, find(root, "prompt_card_plan"))
    click(window, find(root, "prompt_confirm"))
    assert planned == []
    assert "Saving your last change\u2026 Try Plan again in a moment." in said
    assert window.session.plan_asked_week is None
    # The save is over; Plan asks again, and this time the answer runs and counts.
    window.session.pending_save = None
    window._plan_with_left_over()
    assert window._material_page.bridge.sheets.ask
    click(window, find(root, "prompt_card_plan"))
    click(window, find(root, "prompt_confirm"))
    assert planned and planned[0]["with_rest"] is True
    assert window.session.plan_asked_week == window.session.week_start
