"""An error that escapes a Qt slot or timer is kept in flexweek.log and said in words, once.

The words, the five seconds and the size are the ones Jonathan's audit (J33) set; the expected values
here come from that brief, not from what the code prints."""

from __future__ import annotations

import gc
import sys
import threading
import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import pytest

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
    def __init__(
        self,
        folder: Path,
        cap: int = error_log.CAP_BYTES,
        now: Callable[[], datetime] = lambda: MOMENT,
        ui: Callable[[Callable[[], None]], object] | None = None,
    ) -> None:
        self.path = folder / error_log.LOG_NAME
        self.said: list[str] = []
        self.said_threads: list[int] = []
        self.said_in_sheet: list[str] = []
        self.passed_on: list[BaseException] = []
        self.seconds = 100.0
        extra = {} if ui is None else {"on_ui": ui}
        self.errors = SlotErrors(
            ErrorLog(self.path, cap=cap, now=now),
            self._say,
            self.said_in_sheet.append,
            save_words=SAVE_WORDS,
            general_words=GENERAL_WORDS,
            previous=lambda _kind, error, _trace: self.passed_on.append(error),
            steady=lambda: self.seconds,
            **extra,
        )

    def _say(self, words: str) -> None:
        self.said.append(words)
        self.said_threads.append(threading.get_ident())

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


class Unprintable(Exception):
    def __str__(self) -> str:
        raise RuntimeError("this error cannot say what it is")


def entry_bytes(message: str) -> int:
    """What one logged RuntimeError takes on disk: the stamp line, the exception line, the closing newline
    the log adds. The stamp is 22 bytes, the exception line is "RuntimeError: " (14) + message + newline."""
    return 22 + 14 + len(message) + 1 + 1


def test_an_error_whose_text_cannot_be_made_is_still_logged_said_and_passed_on(tmp_path: Path) -> None:
    rig = Rig(tmp_path)
    error = Unprintable()
    rig.fire(error)
    assert rig.said == [GENERAL_WORDS]
    assert rig.passed_on == [error]
    assert "Unprintable" in rig.path.read_text()


def test_a_clock_that_fails_does_not_stop_the_words_the_entry_or_the_hook_it_replaced(
    tmp_path: Path,
) -> None:
    def broken_clock() -> datetime:
        raise RuntimeError("the clock is gone")

    rig = Rig(tmp_path, now=broken_clock)
    error = RuntimeError("in a slot")
    rig.fire(error)
    assert rig.said == [GENERAL_WORDS]
    assert rig.passed_on == [error]
    assert "RuntimeError: in a slot" in rig.path.read_text()


def test_the_hook_it_replaced_still_gets_the_error_when_the_new_hook_itself_breaks(tmp_path: Path) -> None:
    rig = Rig(tmp_path)

    def broken_steady_clock() -> float:
        raise RuntimeError("the monotonic clock failed")

    rig.errors._steady = broken_steady_clock
    error = RuntimeError("in a slot")
    with pytest.raises(RuntimeError, match="monotonic clock failed"):
        rig.fire(error)
    assert rig.passed_on == [error]


@pytest.mark.parametrize("failure", [FileNotFoundError, PermissionError])
def test_a_rotation_that_another_flexweek_won_still_writes_this_entry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failure: type[OSError]
) -> None:
    rig = Rig(tmp_path, cap=200)
    rig.path.write_text("x" * 190)

    def lost_the_race(self: Path, _target: object) -> None:
        if failure is FileNotFoundError:
            self.unlink()
        raise failure("another process got there first")

    monkeypatch.setattr(Path, "replace", lost_the_race)
    rig.fire(RuntimeError("second process"))
    assert "RuntimeError: second process" in rig.path.read_text()


def test_one_entry_bigger_than_the_cap_is_cut_to_fit_and_keeps_its_end(tmp_path: Path) -> None:
    rig = Rig(tmp_path, cap=1500)
    rig.fire(RuntimeError("y" * 5000 + " the end"))
    text = rig.path.read_text()
    assert rig.path.stat().st_size <= 1500
    assert "[2026-11-29 14:05:09]" in text
    assert text.rstrip().endswith("the end")
    assert not rig.path.with_name(error_log.LOG_NAME + ".1").exists()


def test_the_newline_after_each_entry_counts_toward_the_cap(tmp_path: Path) -> None:
    path = tmp_path / error_log.LOG_NAME
    log = ErrorLog(path, cap=100, now=lambda: MOMENT)
    first, second = "a" * 12, "b" * 13
    assert entry_bytes(first) == 50 and entry_bytes(second) == 51
    log.write(RuntimeError, RuntimeError(first), None)
    assert path.stat().st_size == 50
    log.write(RuntimeError, RuntimeError(second), None)
    assert path.stat().st_size <= 100
    assert first in path.with_name(error_log.LOG_NAME + ".1").read_text()


@pytest.mark.parametrize("save_first", [False, True])
def test_a_save_problem_and_a_general_one_with_the_same_text_do_not_silence_each_other(
    tmp_path: Path, save_first: bool
) -> None:
    rig = Rig(tmp_path)
    save_error = RuntimeError("database is locked")
    general_error = RuntimeError("database is locked")
    rig.errors.mark_saving(save_error)
    order = [save_error, general_error] if save_first else [general_error, save_error]
    for error in order:
        rig.fire(error)
        rig.seconds += 2.0
    assert rig.said_in_sheet == [SAVE_WORDS]
    assert rig.said == [GENERAL_WORDS]


def test_the_save_mark_is_used_up_once_it_has_been_read(tmp_path: Path) -> None:
    rig = Rig(tmp_path)
    error = ValueError("bad homework")
    rig.errors.mark_saving(error)
    rig.fire(error)
    rig.seconds += 10.0
    rig.fire(error)
    assert rig.said_in_sheet == [SAVE_WORDS]
    assert rig.said == [GENERAL_WORDS]


def test_the_hook_does_not_keep_a_failed_save_alive(tmp_path: Path) -> None:
    freed: list[bool] = []

    class Tracked(Exception):
        def __del__(self) -> None:
            freed.append(True)

    rig = Rig(tmp_path)

    def fail_a_save() -> None:
        error = Tracked("failed save")
        rig.errors.mark_saving(error)
        rig.fire(error)

    fail_a_save()
    rig.passed_on.clear()
    gc.collect()
    assert freed == [True]


def test_an_error_on_a_worker_thread_is_logged_and_passed_on_but_never_said_from_that_thread(
    tmp_path: Path,
) -> None:
    rig = Rig(tmp_path)
    error = RuntimeError("raised on a worker")
    worker_ids: list[int] = []

    def run() -> None:
        worker_ids.append(threading.get_ident())
        rig.errors(*raised(error))

    with rig.errors.event_loop():
        worker = threading.Thread(target=run)
        worker.start()
        worker.join()
    assert rig.passed_on == [error]
    assert "RuntimeError: raised on a worker" in rig.path.read_text()
    assert worker_ids[0] not in rig.said_threads


def test_an_error_on_a_worker_thread_has_its_words_said_on_the_ui_thread(tmp_path: Path) -> None:
    queued: list[Callable[[], None]] = []
    rig = Rig(tmp_path, ui=queued.append)
    error = RuntimeError("raised on a worker")

    def run() -> None:
        rig.errors(*raised(error))

    with rig.errors.event_loop():
        worker = threading.Thread(target=run)
        worker.start()
        worker.join()
        assert rig.said == []
        assert len(queued) == 1
        queued[0]()
    assert rig.said == [GENERAL_WORDS]
    assert rig.said_threads == [threading.get_ident()]


def test_threads_firing_the_same_error_at_once_say_it_once(tmp_path: Path) -> None:
    class Slow(dict):
        """Widens the gap between reading when an error was last said and writing it down."""

        def get(self, key, default=None):
            found = super().get(key, default)
            time.sleep(0.05)
            return found

    rig = Rig(tmp_path, ui=lambda run: run())
    rig.errors._told_at = Slow()
    with rig.errors.event_loop():
        workers = [
            threading.Thread(target=lambda: rig.errors(*raised(RuntimeError("same")))) for _ in range(6)
        ]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join()
    assert rig.said == [GENERAL_WORDS]


class Sealed(Exception):
    """An exception that refuses new attributes of its own. Python's own (the traceback that contextlib puts
    back) still go through, or no `with` block could carry it."""

    def __setattr__(self, name: str, value: object) -> None:
        if name.startswith("__"):
            super().__setattr__(name, value)
            return
        raise AttributeError(name)


def test_a_save_error_that_refuses_the_mark_still_goes_on_as_itself_and_reopens_the_sheet(
    tmp_path: Path,
) -> None:
    reopened: list[bool] = []
    try:
        with error_log.saving(lambda: reopened.append(True)):
            raise Sealed("the engine refused the save")
    except Sealed:
        pass
    else:
        raise AssertionError("the save's own error did not come out of saving()")
    assert reopened == [True]


def test_a_worker_error_whose_hand_off_to_the_ui_fails_is_logged_and_still_passed_on(tmp_path: Path) -> None:
    def broken(_say: Callable[[], None]) -> None:
        raise RuntimeError("Signal source has been deleted")

    rig = Rig(tmp_path, ui=broken)
    error = ValueError("raised on a worker")

    def run() -> None:
        rig.errors(*raised(error))

    with rig.errors.event_loop():
        worker = threading.Thread(target=run)
        worker.start()
        worker.join()
    assert rig.passed_on == [error]
    assert "Signal source has been deleted" in rig.path.read_text(encoding="utf-8")
