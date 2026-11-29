"""An error nobody expected inside a Qt slot or timer: kept in a log file and said on the screen.

PySide sends an exception that escapes a slot or a timer callback to `sys.excepthook` and the slot just
stops, so a click did nothing and said nothing, and a release build has no console to show it. This
hook, installed once while the window's event loop runs, writes the time and the traceback to
`flexweek.log` and tells the student in words. It then hands the error to the hook it replaced, so a
console still prints it and a test's own recorder still fails the test.
"""

from __future__ import annotations

import sys
import time
import traceback
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from types import TracebackType

from backend import clock as wall_clock

LOG_NAME = "flexweek.log"
# One file is rotated to `<name>.1` once it passes this size, so the last ~1 MB is always on disk.
CAP_BYTES = 512 * 1024
REPEAT_QUIET_SECONDS = 5.0

Hook = Callable[[type[BaseException], BaseException, TracebackType | None], object]


class ErrorLog:
    """Appends one entry per error and keeps the file from growing without end."""

    def __init__(
        self, path: Path, *, cap: int = CAP_BYTES, now: Callable[[], datetime] = wall_clock.now
    ) -> None:
        self._path = path
        self._cap = cap
        self._now = now

    def write(self, kind: type[BaseException], error: BaseException, trace: TracebackType | None) -> None:
        """Never raises: a log that cannot be written must not hide the error that was being logged."""
        text = f"[{self._now():%Y-%m-%d %H:%M:%S}]\n" + "".join(
            traceback.format_exception(kind, error, trace)
        )
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            data = text.encode("utf-8", errors="replace")
            if self._path.is_file() and self._path.stat().st_size + len(data) > self._cap:
                self._path.replace(self._path.with_name(self._path.name + ".1"))
            with self._path.open("ab") as handle:
                handle.write(data + b"\n")
        except OSError:
            return


class SlotErrors:
    """What `sys.excepthook` does while the event loop runs."""

    def __init__(
        self,
        log: ErrorLog,
        tell: Callable[[str], None],
        tell_save: Callable[[str], None],
        *,
        save_words: str,
        general_words: str,
        previous: Hook,
        steady: Callable[[], float] = time.monotonic,
    ) -> None:
        self._log = log
        self._tell = tell
        self._tell_save = tell_save
        self._save_words = save_words
        self._general_words = general_words
        self._previous = previous
        self._steady = steady
        self._running = False
        self._saving_error: BaseException | None = None
        self._told_at: dict[tuple[type, str], float] = {}

    @contextmanager
    def event_loop(self) -> Iterator[None]:
        """Only errors raised while this is open are the slots' errors; others keep Python's own hook."""
        self._running = True
        try:
            yield
        finally:
            self._running = False

    def mark_saving(self, error: BaseException) -> None:
        self._saving_error = error

    def __call__(self, kind: type[BaseException], error: BaseException, trace: TracebackType | None) -> None:
        if not self._running:
            self._previous(kind, error, trace)
            return
        self._log.write(kind, error, trace)
        self._say(kind, error)
        self._previous(kind, error, trace)

    def _say(self, kind: type[BaseException], error: BaseException) -> None:
        key = (kind, str(error))
        now = self._steady()
        last = self._told_at.get(key)
        if last is not None and now - last < REPEAT_QUIET_SECONDS:
            return
        self._told_at[key] = now
        # A sheet that was saving covers the shell's snackbar, so its own notice bar says it there.
        saving = error is self._saving_error
        try:
            if saving:
                self._tell_save(self._save_words)
            else:
                self._tell(self._general_words)
        except Exception:  # noqa: BLE001 - saying it must not become a second unreported error
            self._log.write(*sys.exc_info())  # type: ignore[arg-type]


_installed: SlotErrors | None = None


def install(
    path: Path,
    tell: Callable[[str], None],
    tell_save: Callable[[str], None],
    *,
    save_words: str,
    general_words: str,
) -> SlotErrors:
    """Replaces `sys.excepthook` with the slot-error hook; the one it replaces still gets every error."""
    global _installed
    hook = SlotErrors(
        ErrorLog(path),
        tell,
        tell_save,
        save_words=save_words,
        general_words=general_words,
        previous=sys.excepthook,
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
def saving() -> Iterator[None]:
    """A sheet's save: an error that leaves it is said as "Couldn't save", the sheet and its fields kept."""
    try:
        yield
    except Exception as error:
        if _installed is not None:
            _installed.mark_saving(error)
        raise
