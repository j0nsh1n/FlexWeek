"""An error that escapes a Qt slot or timer is kept in flexweek.log and said in words, once.

The words, the five seconds and the size are the ones Jonathan's audit (J33) set; the expected values
here come from that brief, not from what the code prints."""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

from desktop.native import error_log
from desktop.native.error_log import ErrorLog, SlotErrors

SAVE_WORDS = "Couldn't save. Your changes are still here."
GENERAL_WORDS = (
    "FlexWeek hit a problem and didn't finish that. Try again, and if it keeps happening, "
    "use Report a problem in Settings > Computer."
)
MOMENT = datetime(2026, 11, 29, 14, 5, 9)


def raised(error: BaseException):
    try:
        raise error
    except BaseException as caught:
        return type(caught), caught, caught.__traceback__


class Rig:
    def __init__(self, folder: Path, cap: int = error_log.CAP_BYTES) -> None:
        self.path = folder / error_log.LOG_NAME
        self.said: list[str] = []
        self.said_in_sheet: list[str] = []
        self.passed_on: list[BaseException] = []
        self.seconds = 100.0
        self.errors = SlotErrors(
            ErrorLog(self.path, cap=cap, now=lambda: MOMENT),
            self.said.append,
            self.said_in_sheet.append,
            save_words=SAVE_WORDS,
            general_words=GENERAL_WORDS,
            previous=lambda _kind, error, _trace: self.passed_on.append(error),
            steady=lambda: self.seconds,
        )

    def fire(self, error: BaseException) -> None:
        with self.errors.event_loop():
            self.errors(*raised(error))


def test_a_slot_error_leaves_its_time_and_traceback_in_the_log_and_says_the_general_words(
    tmp_path: Path,
) -> None:
    rig = Rig(tmp_path)
    rig.fire(RuntimeError("the engine panicked"))
    text = rig.path.read_text()
    assert "[2026-11-29 14:05:09]" in text
    assert "Traceback (most recent call last)" in text
    assert "RuntimeError: the engine panicked" in text
    assert rig.said == [GENERAL_WORDS]


def test_an_error_that_left_a_sheet_save_says_the_save_words(tmp_path: Path) -> None:
    rig = Rig(tmp_path)
    error = ValueError("bad homework")
    rig.errors.mark_saving(error)
    rig.fire(error)
    assert rig.said_in_sheet == [SAVE_WORDS]
    assert rig.said == []


def test_a_different_error_after_a_failed_save_says_the_general_words(tmp_path: Path) -> None:
    rig = Rig(tmp_path)
    rig.errors.mark_saving(ValueError("bad homework"))
    rig.fire(RuntimeError("something else"))
    assert rig.said == [GENERAL_WORDS]
    assert rig.said_in_sheet == []


def test_the_same_error_again_within_a_few_seconds_says_nothing_new(tmp_path: Path) -> None:
    rig = Rig(tmp_path)
    rig.fire(RuntimeError("same"))
    rig.seconds += 4.0
    rig.fire(RuntimeError("same"))
    assert rig.said == [GENERAL_WORDS]
    assert rig.path.read_text().count("RuntimeError: same") == 2


def test_the_same_error_after_the_quiet_time_is_said_again(tmp_path: Path) -> None:
    rig = Rig(tmp_path)
    rig.fire(RuntimeError("same"))
    rig.seconds += 6.0
    rig.fire(RuntimeError("same"))
    assert rig.said == [GENERAL_WORDS, GENERAL_WORDS]


def test_another_error_within_the_quiet_time_is_still_said(tmp_path: Path) -> None:
    rig = Rig(tmp_path)
    rig.fire(RuntimeError("one"))
    rig.seconds += 1.0
    rig.fire(RuntimeError("two"))
    assert rig.said == [GENERAL_WORDS, GENERAL_WORDS]


def test_the_log_moves_to_a_dot_one_file_at_its_cap_and_keeps_the_newest(tmp_path: Path) -> None:
    rig = Rig(tmp_path, cap=1500)
    for number in range(40):
        rig.seconds += 10.0
        rig.fire(RuntimeError(f"error number {number}"))
    older = rig.path.with_name(error_log.LOG_NAME + ".1")
    assert older.is_file()
    assert "error number 39" in rig.path.read_text()
    assert rig.path.stat().st_size <= 1500
    assert not rig.path.with_name(error_log.LOG_NAME + ".2").exists()
    assert "error number 0" not in rig.path.read_text() + older.read_text()


def test_every_error_still_goes_to_the_hook_it_replaced(tmp_path: Path) -> None:
    rig = Rig(tmp_path)
    error = RuntimeError("a test must still fail on this")
    rig.fire(error)
    assert rig.passed_on == [error]


def test_an_error_outside_the_event_loop_keeps_the_default_behaviour(tmp_path: Path) -> None:
    rig = Rig(tmp_path)
    error = RuntimeError("at startup")
    rig.errors(*raised(error))
    assert rig.passed_on == [error]
    assert rig.said == []
    assert not rig.path.exists()


def test_a_log_that_cannot_be_written_does_not_stop_the_words(tmp_path: Path) -> None:
    rig = Rig(tmp_path)
    rig.path.mkdir()
    rig.fire(RuntimeError("log is a folder"))
    assert rig.said == [GENERAL_WORDS]


def test_install_hands_errors_to_the_hook_it_replaced_so_a_test_recorder_still_sees_them(
    tmp_path: Path,
) -> None:
    seen: list[BaseException] = []
    before = sys.excepthook
    sys.excepthook = lambda _kind, error, _trace: seen.append(error)
    said: list[str] = []
    said_in_sheet: list[str] = []
    hook = error_log.install(
        tmp_path / error_log.LOG_NAME,
        said.append,
        said_in_sheet.append,
        save_words=SAVE_WORDS,
        general_words=GENERAL_WORDS,
    )
    try:
        error = RuntimeError("raised in a slot")
        with hook.event_loop():
            sys.excepthook(*raised(error))
    finally:
        error_log.uninstall(hook)
        sys.excepthook = before
    assert seen == [error]
    assert said == [GENERAL_WORDS]


def test_saving_marks_an_error_that_leaves_it_and_lets_it_go_on(tmp_path: Path) -> None:
    said: list[str] = []
    said_in_sheet: list[str] = []
    before = sys.excepthook
    sys.excepthook = lambda _kind, _error, _trace: None
    hook = error_log.install(
        tmp_path / error_log.LOG_NAME,
        said.append,
        said_in_sheet.append,
        save_words=SAVE_WORDS,
        general_words=GENERAL_WORDS,
    )
    try:
        try:
            with error_log.saving():
                raise ValueError("the engine refused the save")
        except ValueError as error:
            with hook.event_loop():
                sys.excepthook(type(error), error, error.__traceback__)
        else:
            raise AssertionError("saving() swallowed the error")
    finally:
        error_log.uninstall(hook)
        sys.excepthook = before
    assert said_in_sheet == [SAVE_WORDS]
    assert said == []
