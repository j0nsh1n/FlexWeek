# ruff: noqa: F811
"""An error nobody expected inside a Qt slot or timer is said on the screen and kept in flexweek.log.

A homework save whose engine call raises leaves the sheet open with what was typed and says "Couldn't
save. Your changes are still here." on the sheet's own notice bar. Any other slot or timer error says the
general words on the snackbar. Both go to the hook the test recorded first, so a real failure still fails
a test. The words are the ones Jonathan's audit (J33) set."""

from __future__ import annotations

import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

import pytest

pytest.importorskip("PySide6")

from PySide6.QtCore import QTimer  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from desktop.native import error_log  # noqa: E402
from desktop.native.window import NativeWindow  # noqa: E402
from desktop.tests.sheets.support_material_sheet_fixtures import (  # noqa: E402,F401
    qapp,
    sheets,
    shell,
    type_homework,
)
from desktop.tests.waiting import wait_until  # noqa: E402

SAVE_WORDS = "Couldn't save. Your changes are still here."
GENERAL_WORDS = (
    "FlexWeek hit a problem and didn't finish that. Try again, and if it keeps happening, "
    "use Report a problem in Settings > Computer."
)


@dataclass
class Hooked:
    log: Path
    seen: list[BaseException] = field(default_factory=list)


@pytest.fixture()
def hooked(shell: NativeWindow, tmp_path: Path) -> Iterator[Hooked]:
    """The app's hook, installed over a recorder of the test's own, the way the app installs it over
    Python's default one; the recorder is what fails a test on an error."""
    found = Hooked(log=tmp_path / error_log.LOG_NAME)
    before = sys.excepthook
    sys.excepthook = lambda _kind, error, _trace: found.seen.append(error)
    errors = error_log.install(
        found.log,
        shell.tell_problem,
        shell.tell_save_problem,
        save_words=SAVE_WORDS,
        general_words=GENERAL_WORDS,
    )
    try:
        with errors.event_loop():
            yield found
    finally:
        error_log.uninstall(errors)
        sys.excepthook = before


def refuse_the_save(*_args, **_kwargs) -> None:
    raise RuntimeError("the engine refused the homework")


def test_a_homework_save_that_raises_keeps_the_sheet_and_its_fields_and_says_the_save_words(
    qapp: QApplication, shell: NativeWindow, sheets, hooked: Hooked, monkeypatch: pytest.MonkeyPatch
) -> None:
    shell._material_page.bridge.addHomework()
    type_homework(sheets, "Chemistry lab")
    sheets.next()
    sheets.next()
    sheets.setText("estimate", "45")
    assert sheets.form["step"] == 2
    monkeypatch.setattr(shell.session, "add_homework", refuse_the_save)

    QTimer.singleShot(0, sheets.save)
    wait_until(qapp, lambda: sheets.notice == SAVE_WORDS, what=lambda: f"notice was {sheets.notice!r}")

    assert sheets.kind == "homework"
    assert sheets.form["step"] == 2
    assert sheets.form["estimate"] == "45"
    assert sheets._homework.candidate()["title"] == "Chemistry lab"
    assert not [item for item in shell.session.assignments.values() if item["title"] == "Chemistry lab"]
    assert [str(error) for error in hooked.seen] == ["the engine refused the homework"]
    assert "RuntimeError: the engine refused the homework" in hooked.log.read_text()


def test_a_timer_that_raises_says_the_general_words_on_the_snackbar(
    qapp: QApplication, shell: NativeWindow, sheets, hooked: Hooked
) -> None:
    bridge = shell._material_page.bridge

    def boom() -> None:
        raise ValueError("a binding refused its input")

    QTimer.singleShot(0, boom)
    wait_until(
        qapp, lambda: bridge.snackText == GENERAL_WORDS, what=lambda: f"snackbar was {bridge.snackText!r}"
    )

    assert bridge.snackAction == ""
    assert [str(error) for error in hooked.seen] == ["a binding refused its input"]
    assert "ValueError: a binding refused its input" in hooked.log.read_text()


def test_an_error_that_is_not_a_save_does_not_use_the_save_words_while_a_sheet_is_open(
    qapp: QApplication, shell: NativeWindow, sheets, hooked: Hooked
) -> None:
    bridge = shell._material_page.bridge
    bridge.addHomework()
    type_homework(sheets, "Chemistry lab")

    def boom() -> None:
        raise ValueError("not a save")

    QTimer.singleShot(0, boom)
    wait_until(
        qapp, lambda: bridge.snackText == GENERAL_WORDS, what=lambda: f"snackbar was {bridge.snackText!r}"
    )
    assert sheets.notice != SAVE_WORDS
    assert sheets.kind == "homework"
