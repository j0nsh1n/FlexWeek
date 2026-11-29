"""Study hours and School hours as Material Settings edits them.

The rules and messages live in the Rust app core (`engine/app/src/views/settings_prefs.rs`). This
module forwards to `StudyHoursCore`, `SchoolHoursCore`, and `settings_grid_clock` while keeping
the same Python attributes and methods callers and tests expect.
"""

from __future__ import annotations

import json
from typing import Any

import flexweek_engine  # type: ignore[import-untyped]

NEW_WINDOW: dict[str, Any] = json.loads(flexweek_engine.SETTINGS_NEW_WINDOW_JSON)
NEW_PROTECTED: dict[str, Any] = json.loads(flexweek_engine.SETTINGS_NEW_PROTECTED_JSON)


def grid_clock(text: str, *, end: bool = False) -> str | None:
    """HH:MM on the 15-minute grid for a time the student typed, or None when it is not a time. An end
    of the day is 24:00."""
    return flexweek_engine.settings_grid_clock(str(text), bool(end))


class StudyHours:
    """The study windows and protected times being edited. Nothing is saved until `problem()` is empty
    and the bridge sends `saved_windows()`, `saved_protected()` and the cutoff."""

    def __init__(self) -> None:
        self._core = flexweek_engine.StudyHoursCore()
        self.windows: list[dict[str, Any]] = []
        self.protected_rows: list[dict[str, Any]] = []
        self._tables: dict[int, str] = {
            id(self.windows): "windows",
            id(self.protected_rows): "protected",
        }

    def _sync(self) -> None:
        self.windows[:] = json.loads(self._core.raw_windows_json())
        self.protected_rows[:] = json.loads(self._core.raw_protected_json())

    @property
    def dirty(self) -> bool:
        return bool(self._core.dirty)

    @dirty.setter
    def dirty(self, value: bool) -> None:
        self._core.dirty = bool(value)

    @property
    def error(self) -> str:
        return str(self._core.error)

    @error.setter
    def error(self, value: str) -> None:
        self._core.error = str(value)

    def load(self, prefs: dict[str, Any]) -> None:
        self._core.load(json.dumps(prefs))
        self._sync()

    def add_window(self, row: dict[str, Any] | None = None) -> None:
        self._core.add_window(json.dumps(row))
        self._sync()

    def add_preset(self, name: str) -> bool:
        added = bool(self._core.add_preset(name))
        self._sync()
        return added

    def add_protected(self) -> None:
        self._core.add_protected()
        self._sync()

    def remove(self, rows: list[dict[str, Any]], index: int) -> None:
        self._core.remove(self._tables.get(id(rows), ""), index)
        self._sync()

    def toggle_day(self, rows: list[dict[str, Any]], index: int, day: int) -> None:
        self._core.toggle_day(self._tables.get(id(rows), ""), index, day)
        self._sync()

    def set_time(self, rows: list[dict[str, Any]], index: int, field: str, text: str) -> None:
        self._core.set_time(self._tables.get(id(rows), ""), index, field, text)
        self._sync()

    def set_text(self, rows: list[dict[str, Any]], index: int, field: str, text: str) -> None:
        self._core.set_text(self._tables.get(id(rows), ""), index, field, text)
        self._sync()

    def set_kind(self, index: int, kind: str) -> None:
        self._core.set_kind(index, kind)
        self._sync()

    def problem(self) -> str:
        """The first thing wrong with the draft, in the Widgets dialogs' words, or ''."""
        return str(self._core.problem())

    def saved_windows(self) -> list[dict[str, Any]]:
        return list(json.loads(self._core.saved_windows_json()))

    def saved_protected(self) -> list[dict[str, Any]]:
        return list(json.loads(self._core.saved_protected_json()))

    def window_rows(self) -> list[dict[str, Any]]:
        return list(json.loads(self._core.window_rows_json()))

    def protected_view(self) -> list[dict[str, Any]]:
        return list(json.loads(self._core.protected_view_json()))


class SchoolHours:
    """The usual School: its days and times, as the Widgets School hours dialog asks them."""

    def __init__(self) -> None:
        self._core = flexweek_engine.SchoolHoursCore()

    @property
    def days(self) -> list[int]:
        return list(self._core.days)

    @property
    def start(self) -> str:
        return str(self._core.start)

    @property
    def end(self) -> str:
        return str(self._core.end)

    @property
    def exists(self) -> bool:
        return bool(self._core.exists)

    @property
    def dirty(self) -> bool:
        return bool(self._core.dirty)

    @dirty.setter
    def dirty(self, value: bool) -> None:
        self._core.dirty = bool(value)

    @property
    def error(self) -> str:
        return str(self._core.error)

    @error.setter
    def error(self, value: str) -> None:
        self._core.error = str(value)

    def load(self, school: dict[str, Any] | None) -> None:
        self._core.load(json.dumps(school))

    def toggle_day(self, day: int) -> None:
        self._core.toggle_day(day)

    def set_time(self, field: str, text: str) -> None:
        self._core.set_time(field, text)

    def minutes(self) -> int:
        return int(self._core.minutes())

    def problem(self) -> str:
        return str(self._core.problem())
