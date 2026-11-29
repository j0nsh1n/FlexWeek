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
    monkeypatch.setattr(window.session, "plan_left", lambda ids, **_: said.append(("plan", list(ids))))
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


@pytest.mark.parametrize(
    ("button", "expected"),
    [("prompt_card_plan", [("plan", ["late", "carry"])]), ("prompt_card_did", [("did", ["late", "carry"])])],
)
def test_the_answers_do_what_the_widgets_sheet_did(qapp, window, monkeypatch, button, expected) -> None:
    root, said = _asked(qapp, window, monkeypatch)
    click(window, find(root, button))
    click(window, find(root, "prompt_confirm"))
    assert said == expected
    assert not window._material_page.bridge.sheets.ask
    assert window.session.plan_asked_week == window.session.week_start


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


@pytest.mark.parametrize("how", ["plan", "did", "not", "cancel", "esc"])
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
