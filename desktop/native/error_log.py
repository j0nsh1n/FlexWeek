"""An error nobody expected inside a Qt slot or timer: kept in a log file and said on the screen.

PySide sends an exception that escapes a slot or a timer callback to `sys.excepthook` and the slot just
stops, so a click did nothing and said nothing, and a release build has no console to show it. This
hook, installed once while the window's event loop runs, writes the time and the traceback to
`flexweek.log` and tells the student in words. It then hands the error to the hook it replaced, so a
console still prints it and a test's own recorder still fails the test.
"""

from __future__ import annotations

import sys
import threading
import time
import traceback
from collections.abc import Callable, Iterator
from contextlib import contextmanager, suppress
from datetime import datetime
from functools import partial
from pathlib import Path
from types import TracebackType

from backend import clock as wall_clock

LOG_NAME = "flexweek.log"
# One file is rotated to `<name>.1` once it passes this size, so the last ~1 MB is always on disk.
CAP_BYTES = 512 * 1024
REPEAT_QUIET_SECONDS = 5.0
CUT_MARK = b"... cut: the start of this entry was too long to keep ...\n"
# Set on an exception that left a sheet's save; the hook reads it once and removes it, so nothing here
# holds the exception (and the screens in its traceback) alive.
SAVING_MARK = "_flexweek_was_saving"

Hook = Callable[[type[BaseException], BaseException, TracebackType | None], object]


class ErrorLog:
    """Appends one entry per error and keeps the file from growing without end."""

    def __init__(
        self, path: Path, *, cap: int = CAP_BYTES, now: Callable[[], datetime] = wall_clock.now
    ) -> None:
        self._path = path
        self._cap = cap
        self._now = now
        self._lock = threading.Lock()

    def write(self, kind: type[BaseException], error: BaseException, trace: TracebackType | None) -> None:
        """Never raises: a log that cannot be written must not hide the error that was being logged."""
        try:
            data = self._entry(kind, error, trace)
            with self._lock:
                self._append(data)
        except Exception:  # noqa: BLE001 - nothing may escape the hook that is reporting an error
            return

    def _entry(self, kind: type[BaseException], error: BaseException, trace: TracebackType | None) -> bytes:
        """The time, the traceback and the closing newline, cut from the front to fit under the cap."""
        try:
            stamp = f"[{self._now():%Y-%m-%d %H:%M:%S}]\n"
        except Exception:  # noqa: BLE001 - a broken clock still leaves the traceback
            stamp = "[time unknown]\n"
        head = stamp.encode("utf-8", errors="replace")
        body = "".join(traceback.format_exception(kind, error, trace)).encode("utf-8", errors="replace")
        room = self._cap - 1 - len(head)
        if len(body) <= room:
            return head + body + b"\n"
        kept = max(room - len(CUT_MARK), 0)
        tail = body[len(body) - kept :].decode("utf-8", errors="ignore").encode("utf-8")
        return (head + CUT_MARK + tail)[: self._cap - 1] + b"\n"

    def _append(self, data: bytes) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        try:
            if self._path.stat().st_size + len(data) > self._cap:
                self._path.replace(self._path.with_name(self._path.name + ".1"))
        except OSError:
            # Another FlexWeek rotated it first, or holds it open: this entry goes in the file that is there.
            pass
        with self._path.open("ab") as handle:
            handle.write(data)


def mark_saving(error: BaseException) -> None:
    """Says the error left a sheet's save, for the hook to read. An exception that refuses the mark goes on
    unmarked rather than being replaced by the refusal."""
    with suppress(AttributeError, TypeError):
        object.__setattr__(error, SAVING_MARK, True)


def _take_saving(error: BaseException) -> bool:
    """Whether the error was marked as a save's, and takes the mark off."""
    marked = getattr(error, SAVING_MARK, False) is True
    if marked:
        with suppress(AttributeError, TypeError):
            object.__delattr__(error, SAVING_MARK)
    return marked


def _text_of(error: BaseException) -> str:
    try:
        return str(error)
    except Exception:  # noqa: BLE001 - an error that cannot say what it is still gets its words
        return ""


Said = Callable[[str], None]


class SlotErrors:
    """What `sys.excepthook` does while the event loop runs."""

    def __init__(
        self,
        log: ErrorLog,
        tell: Said,
        tell_save: Said,
        *,
        save_words: str,
        general_words: str,
        previous: Hook,
        steady: Callable[[], float] = time.monotonic,
        on_ui: Callable[[Callable[[], None]], object] | None = None,
    ) -> None:
        self._log = log
        self._tell = tell
        self._tell_save = tell_save
        self._save_words = save_words
        self._general_words = general_words
        self._previous = previous
        self._steady = steady
        self._on_ui = on_ui
        self._running = False
        self._ui_thread = threading.get_ident()
        self._lock = threading.Lock()
        self._told_at: dict[tuple[bool, type, str], float] = {}

    @contextmanager
    def event_loop(self) -> Iterator[None]:
        """Only errors raised while this is open are the slots' errors; others keep Python's own hook."""
        self._ui_thread = threading.get_ident()
        self._running = True
        try:
            yield
        finally:
            self._running = False

    def mark_saving(self, error: BaseException) -> None:
        mark_saving(error)

    def __call__(self, kind: type[BaseException], error: BaseException, trace: TracebackType | None) -> None:
        try:
            if self._running:
                self._handle(kind, error, trace)
        finally:
            self._previous(kind, error, trace)

    def _handle(self, kind: type[BaseException], error: BaseException, trace: TracebackType | None) -> None:
        self._log.write(kind, error, trace)
        saving = _take_saving(error)
        if not self._is_new(saving, kind, error):
            return
        tell, words = (self._tell_save, self._save_words) if saving else (self._tell, self._general_words)
        say = partial(self._say, tell, words)
        if threading.get_ident() == self._ui_thread:
            say()
        elif self._on_ui is not None:
            try:
                self._on_ui(say)
            except Exception:  # noqa: BLE001 - a hand-off that fails (the window already gone) is logged, not raised
                self.log_current()

    def _is_new(self, saving: bool, kind: type[BaseException], error: BaseException) -> bool:
        """The same words are not said again within a few seconds. A save's words and the general ones are
        separate kinds, so one does not silence the other."""
        key = (saving, kind, _text_of(error))
        with self._lock:
            now = self._steady()
            last = self._told_at.get(key)
            if last is not None and now - last < REPEAT_QUIET_SECONDS:
                return False
            for old in [old for old, at in self._told_at.items() if now - at >= REPEAT_QUIET_SECONDS]:
                del self._told_at[old]
            self._told_at[key] = now
            return True

    def _say(self, tell: Said, words: str) -> None:
        try:
            tell(words)
        except Exception:  # noqa: BLE001 - saying it must not become a second unreported error
            self.log_current()

    def log_current(self) -> None:
        """Logs the error being handled right now, one that is not the slot's own."""
        self._log.write(*sys.exc_info())  # type: ignore[arg-type]


_installed: SlotErrors | None = None


def install(
    path: Path,
    tell: Said,
    tell_save: Said,
    *,
    save_words: str,
    general_words: str,
    on_ui: Callable[[Callable[[], None]], object] | None = None,
) -> SlotErrors:
    """Replaces `sys.excepthook` with the slot-error hook; the one it replaces still gets every error.
    `on_ui` runs a callable on the UI thread; without it, an error raised on another thread is only logged."""
    global _installed
    hook = SlotErrors(
        ErrorLog(path),
        tell,
        tell_save,
        save_words=save_words,
        general_words=general_words,
        previous=sys.excepthook,
        on_ui=on_ui,
    )
    sys.excepthook = hook  # type: ignore[assignment]
    _installed = hook
    return hook


def uninstall(hook: SlotErrors) -> None:
    global _installed
    if sys.excepthook is hook:
        sys.excepthook = hook._previous  # type: ignore[assignment]
    if _installed is hook:
        _installed = None


@contextmanager
def saving(reopen: Callable[[], object] | None = None) -> Iterator[None]:
    """A sheet's save: an error that leaves it is said as "Couldn't save", the sheet and its fields kept.
    `reopen` puts back a sheet that closed before saving, so the error finds it open."""
    try:
        yield
    except Exception as error:
        mark_saving(error)
        if reopen is not None:
            try:
                reopen()
            except Exception:  # noqa: BLE001 - the save's own error is the one to report
                if _installed is not None:
                    _installed.log_current()
        raise
