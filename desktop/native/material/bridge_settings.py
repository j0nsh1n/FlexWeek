"""Settings for the Material shell.

QML calls the slots. Preferences go through NativeSession, the same ones the
Widgets settings write. The look file's material object is the preset, the
advanced draft, and the keyboard-shortcut switch. A control with nowhere to
save is not built; the flags below say which those are.
"""

from __future__ import annotations

import copy
import json
from typing import Any

import flexweek_engine  # type: ignore[import-untyped]
from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot
from PySide6.QtGui import QGuiApplication

from backend import clock as wall_clock
from desktop.native import feedback
from desktop.native.fields import (
    save_week_starts_on,
    week_start_day,
    week_start_notice,
    week_starts_on,
)
from desktop.native.material.bridge_hours import SchoolHours, StudyHours
from desktop.native.material.bridge_month import _ROLES, read_cells
from desktop.native.material.bridge_rows import Labels, Rows
from desktop.native.material.theme import (
    ACCENT_LABELS,
    ACCENT_LOCKED,
    ACCENTS,
    BLOCK_STYLES,
    CATEGORY_KEYS,
    CORNER_RANGE,
    DEFAULT_CONTRAST,
    DEFAULT_PRESET,
    FONT_LABELS,
    FONTS,
    HOUR_LINES,
    HOUR_RANGE,
    LOOK_TIERS,
    MOTION_SPEEDS,
    ONE_MODE,
    PAD_RANGE,
    PRESETS,
    SAVED_MODES,
    SCALE_RANGE,
    SETTINGS_NAV_DEFAULT,
    SETTINGS_NAV_RANGE,
    SHADOW_RANGE,
    _float_in,
    _hex,
    accented,
    advanced_default,
    advanced_overrides,
    dress_theme,
    export_document,
    hour_row_px,
    import_document,
    kept_material,
    mode_of,
    pack_material,
    read_accent,
    read_advanced,
    read_font,
    read_letter_keys,
    read_look_tier,
    read_material_choice,
    read_saved_material,
    read_settings_nav_width,
    read_shortcuts,
    read_system_bar,
    reading_problems,
    resolved_mode,
    scheme,
    shown_font,
    store_material,
    theme_object,
)
from desktop.native.settings_copy import (
    DOT_WORDS,
    PAIR_CLOSED,
    PAIR_ONCE,
    RELAY_SENTENCE,
    UNREACHABLE_WORDS,
    clock_warning_words,
    countdown_words,
    pair_problem,
    seen_words,
    sync_state,
    tries_words,
)
from desktop.native.sound import Bell
from desktop.native.spotify import SpotifyPlayer
from desktop.native.update import install_kind, offers_developer_builds
from desktop.native.version import CHANNEL, VERSION

_FIELDS = frozenset(flexweek_engine.preference_fields())
_TABLES = json.loads(flexweek_engine.settings_static_tables())
SECTIONS = ("look", "planning", "focus", "alerts", "computer", "sync")
PAIR_TTL_SECONDS = 300
SYNC_STATUS_LABELS: dict[str, tuple[str, str]] = {
    "synced": ("Synced", "ok"),
    "syncing": ("Syncing", "info"),
    "problem": ("Not synced", "error"),
    "idle": ("Not synced", "warn"),
    "off": ("Not linked", "muted"),
}
CUTOFFS: tuple[str, ...] = tuple(_TABLES["cutoffs"])
REMINDERS: tuple[str, ...] = tuple(_TABLES["reminders"])
# Minutes before a block that a reminder may fire: the Widgets spinner's range, one minute a step.
LEAD_MAX: int = int(_TABLES["leadMax"])
# How often an open pairing code's countdown and tries are read again.
PAIR_TICK_MS = 1000
# How long a Pair waits for the new offer before freeing Copy and Start a new code.
PAIR_START_TIMEOUT_MS = 15000
REMINDER_CHIPS: tuple[dict[str, str], ...] = tuple(_TABLES["reminderChips"])
AUDIO: tuple[tuple[str, str], ...] = tuple(tuple(pair) for pair in _TABLES["audio"])
AUDIO_VALUES = {value for _label, value in AUDIO}
TONES: tuple[dict[str, str], ...] = tuple(_TABLES["tones"])
TIMER_CHOICES: tuple[dict[str, str], ...] = tuple(_TABLES["timerChoices"])
SAVE_REFUSED: str = str(_TABLES["saveRefused"])
# Open on: the four screens FlexWeek can start on. Nothing saved opens on the week.
OPEN_ON: tuple[dict[str, str], ...] = tuple(_TABLES["openOn"])
OPEN_ON_VALUES = {item["value"] for item in OPEN_ON}
ANIMATIONS: tuple[dict[str, str], ...] = tuple(_TABLES["animations"])
ANIMATION_VALUES = {item["value"] for item in ANIMATIONS}
# Capability names resolved in Rust: weekend_homework_free, buffer_min, urgent_first,
# split_long_tasks, show_weekends. Kept as module attributes so tests can monkeypatch them.
_CAPS = json.loads(flexweek_engine.settings_capabilities())
_WEEKEND_FREE: str | None = _CAPS["weekend_free"]
_BUFFER: str | None = _CAPS["buffer"]
_URGENT: str | None = _CAPS["urgent"]
_SPLIT: str | None = _CAPS["split"]
_SHOW_WEEKENDS: str | None = _CAPS["show_weekends"]
TEXT_SIZES = {"small": 0.9, "normal": 1.0, "large": 1.3, "larger": 1.6}
# Sharp and pill are the two ends of the corner dial; rounded leaves it on the preset's own radius.
CORNER_SHAPES: dict[str, int | None] = {"sharp": 0, "rounded": None, "pill": CORNER_RANGE[1]}
DENSITY_CHOICES = ("comfortable", "compact")


def _noop() -> None:
    return None


def _caps_json() -> str:
    return json.dumps(
        {
            "weekend_free": _WEEKEND_FREE,
            "buffer": _BUFFER,
            "urgent": _URGENT,
            "split": _SPLIT,
            "show_weekends": _SHOW_WEEKENDS,
        }
    )


def _corner_shape(corner: int | None) -> str:
    """The shape card a corner radius matches, or empty when a slider put it between."""
    for name, value in CORNER_SHAPES.items():
        if corner == value:
            return name
    return ""


_GROUPS = {
    "shape": ("corner",),
    "density": ("hour", "padding", "rail"),
    "type": ("scale",),
    "motion": ("motion",),
    "depth": ("shadow",),
    "calendar": ("block", "lines", "now", "today", "times", "lengths", "cat"),
}


def _prefs_of(window: QObject) -> dict[str, Any]:
    raw = getattr(getattr(window, "session", None), "preferences", None)
    return raw if isinstance(raw, dict) else {}


def _reminder_state(prefs: dict[str, Any]) -> tuple[str, list[dict[str, str]]]:
    """Off/5/10/15 for a new pick. A legal saved lead that is not one of those stays visible."""
    chosen, chips_json = flexweek_engine.settings_reminder_state(json.dumps(prefs))
    return str(chosen), list(json.loads(chips_json))


def _timer_state(prefs: dict[str, Any], custom_open: bool) -> dict[str, Any]:
    """The focus timer as the page shows it: which of Short, Standard and Long the saved lengths are, or
    Custom, and each length with the slider's smallest value and step (15 while splitting)."""
    return dict(json.loads(flexweek_engine.settings_timer_state(json.dumps(prefs), bool(custom_open))))


class PassiveWeekBridge(QObject):
    """Passive read-only week projection for the settings preview."""

    changed = Signal()
    homeworkChanged = Signal()

    def __init__(self, live: QObject, parent: QObject) -> None:
        super().__init__(parent)
        self.setObjectName("passiveWeekBridge")
        self._live = live
        live.changed.connect(self.changed)
        live.homeworkChanged.connect(self.homeworkChanged)

    @Property(int, notify=changed)
    def columns(self) -> int:
        return int(self._live.columns)  # type: ignore[attr-defined]

    @Property(int, notify=homeworkChanged)
    def homeworkCount(self) -> int:
        return int(self._live.homeworkCount)  # type: ignore[attr-defined]

    @Property(QObject, constant=True)
    def homework(self) -> QObject:
        return self._live.homework  # type: ignore[attr-defined]

    @Slot()
    def toggleWeekends(self) -> None:
        pass

    @Slot(str, int, int)
    def placeHomework(self, block_id: str, day: int, minute: int) -> None:
        pass

    @Slot()
    def plan(self) -> None:
        pass

    @Slot(str)
    def planOne(self, assignment_id: str) -> None:
        pass

    @Slot(str)
    def toggleDone(self, assignment_id: str) -> None:
        pass


class PassiveDayBridge(QObject):
    """Passive read-only day board projection for the settings preview.

    Forwards read-only presentation properties and models from the day screen
    while isolating all action slots (navigation, focus, homework completion)
    so preview interaction cannot mutate live session or planner state.
    """

    changed = Signal()
    dateOpened = Signal()

    def __init__(self, live: QObject, parent: QObject) -> None:
        super().__init__(parent)
        self.setObjectName("passiveDayBridge")
        self._live = live
        live.changed.connect(self.changed)
        opened = getattr(live, "dateOpened", None)
        if opened is not None and hasattr(opened, "connect"):
            opened.connect(self.dateOpened)

    @Property(str, notify=changed)
    def leftLine(self) -> str:
        return str(self._live.leftLine)  # type: ignore[attr-defined]

    @Property(bool, notify=changed)
    def waiting(self) -> bool:
        return bool(self._live.waiting)  # type: ignore[attr-defined]

    @Property(str, notify=changed)
    def loadError(self) -> str:
        return str(self._live.loadError)  # type: ignore[attr-defined]

    @Property(int, notify=changed)
    def leftCount(self) -> int:
        return int(self._live.leftCount)  # type: ignore[attr-defined]

    @Property(bool, notify=changed)
    def showNow(self) -> bool:
        return bool(self._live.showNow)  # type: ignore[attr-defined]

    @Property(str, notify=changed)
    def nowTitle(self) -> str:
        return str(self._live.nowTitle)  # type: ignore[attr-defined]

    @Property(int, notify=changed)
    def nowMinutes(self) -> int:
        return int(self._live.nowMinutes)  # type: ignore[attr-defined]

    @Property(str, notify=changed)
    def nowLine(self) -> str:
        return str(self._live.nowLine)  # type: ignore[attr-defined]

    @Property(bool, notify=changed)
    def nowBusy(self) -> bool:
        return bool(self._live.nowBusy)  # type: ignore[attr-defined]

    @Property(int, notify=changed)
    def ringCount(self) -> int:
        return int(self._live.ringCount)  # type: ignore[attr-defined]

    @Property(str, notify=changed)
    def ringCaption(self) -> str:
        return str(self._live.ringCaption)  # type: ignore[attr-defined]

    @Property(float, notify=changed)
    def ringShare(self) -> float:
        return float(self._live.ringShare)  # type: ignore[attr-defined]

    @Property(QObject, constant=True)
    def upNext(self) -> QObject:
        return self._live.upNext  # type: ignore[attr-defined]

    @Property(QObject, constant=True)
    def doneRows(self) -> QObject:
        return self._live.doneRows  # type: ignore[attr-defined]

    @Property(int, notify=changed)
    def year(self) -> int:
        return int(self._live.year)  # type: ignore[attr-defined]

    @Property(int, notify=changed)
    def month(self) -> int:
        return int(self._live.month)  # type: ignore[attr-defined]

    @Property(int, notify=changed)
    def miniDay(self) -> int:
        return int(self._live.miniDay)  # type: ignore[attr-defined]

    @Property(int, notify=changed)
    def dayIndex(self) -> int:
        return int(self._live.dayIndex)  # type: ignore[attr-defined]

    @Property(int, notify=changed)
    def openingMinute(self) -> int:
        return int(self._live.openingMinute)  # type: ignore[attr-defined]

    @Property(str, notify=changed)
    def iso(self) -> str:
        return str(self._live.iso)  # type: ignore[attr-defined]

    @Property(QObject, constant=True)
    def blocks(self) -> QObject:
        return self._live.blocks  # type: ignore[attr-defined]

    @Slot()
    def previousDay(self) -> None:
        pass

    @Slot()
    def nextDay(self) -> None:
        pass

    @Slot(int)
    def pickDay(self, day: int) -> None:
        pass

    @Slot()
    def startFocus(self) -> None:
        pass

    @Slot(str)
    def finishHomework(self, assignment_id: str) -> None:
        pass


class PassiveMonthBridge(QObject):
    """Passive read-only month projection for the settings preview.

    Forwards read-only calendar models and presentation properties while isolating
    all action slots from mutating the live planner or session navigation.
    On cold entry where no live month has been opened, initializes a passive
    calendar projection so populated dates and headers render without altering
    live session state.
    """

    changed = Signal()

    def __init__(self, live: QObject, parent: QObject) -> None:
        super().__init__(parent)
        self.setObjectName("passiveMonthBridge")
        self._live = live
        self._cell_rows: list[dict[str, Any]] = []
        self._weekday_names: list[str] = []
        self._dates = Rows(_ROLES, self)
        self._weekdays = Labels(self)
        self._lines = Labels(self)
        self._selected = ""
        self._heading = ""

        # Lifecycle, account ownership, and request tracking
        self._account_id: str | None = None
        self._snapshot_month: str | None = None
        self._preview_snapshot: dict | None = None
        self._asked_month = ""
        self._failed_month: str | None = None
        self._load_error = ""
        self._loading = False
        self._request_counter = 0
        self._request_token: tuple[str, str, int, int] | None = None

        live.changed.connect(self._on_live_changed)
        session = self._session()
        self._month_gen = getattr(session, "_month_gen", 0) if session is not None else 0
        changed = getattr(session, "week_changed", None)
        if changed is not None and hasattr(changed, "connect"):
            changed.connect(self._on_week_changed)
        acct_changed = getattr(session, "account_changed", None)
        if acct_changed is not None and hasattr(acct_changed, "connect"):
            acct_changed.connect(self._on_account_changed)

        if self._is_preview_active():
            self.reload(fetch=True)
        else:
            self.reload(fetch=False)

    def _session(self) -> Any:
        return getattr(self._live, "_session", lambda: None)()

    def _is_preview_active(self) -> bool:
        parent = self.parent()
        settings = getattr(parent, "_settings", None)
        if settings is None:
            return True
        page = getattr(settings, "_page", "")
        view = getattr(settings, "_preview_view", "")
        # print("IS_ACTIVE_CHECK", "page=", page, "view=", view)
        return bool(page == "advanced" and view == "month")

    def _target_month(self) -> str:
        session = self._session()
        if session is None:
            return ""
        target = getattr(session, "selected_month", None)
        if not target:
            today_iso = getattr(session, "today_iso", lambda: "")()
            target = today_iso[:7] if today_iso else ""
        return target or ""

    def clear(self) -> None:
        """Immediately clear all preview content, snapshots, and in-flight requests."""
        self._account_id = None
        self._snapshot_month = None
        self._preview_snapshot = None
        self._request_counter += 1
        self._request_token = None
        self._loading = False
        self._load_error = ""
        self._failed_month = None
        self._asked_month = ""
        self._selected = ""
        self._heading = ""
        if self._cell_rows:
            self._cell_rows = []
            self._dates.set_rows([])
        if self._weekday_names:
            self._weekday_names = []
            self._weekdays.set_rows([])
        self.changed.emit()

    def _on_live_changed(self) -> None:
        session = self._session()
        if session is None or getattr(session, "account", None) is None:
            self.clear()
            return
        self.reload(fetch=self._is_preview_active())

    def _on_week_changed(self) -> None:
        session = self._session()
        if session is None or getattr(session, "account", None) is None:
            self.clear()
            return
        current_gen = getattr(session, "_month_gen", 0)
        if current_gen != self._month_gen:
            self._month_gen = current_gen
            self._preview_snapshot = None
            self._snapshot_month = None
            self._asked_month = ""
            self._failed_month = None
            self._load_error = ""
            self._request_counter += 1
            self._request_token = (
                self._account_id or "",
                self._target_month(),
                self._request_counter,
                current_gen,
            )
        elif not self._is_preview_active():
            self._preview_snapshot = None
            self._asked_month = ""
        self.reload(fetch=self._is_preview_active())

    def _on_account_changed(self, account: Any = None) -> None:
        if account is None:
            self.clear()
            return
        new_id = str(account.get("id") if isinstance(account, dict) else getattr(account, "id", ""))
        if self._account_id is not None and self._account_id != new_id:
            self.clear()
        self.reload(fetch=self._is_preview_active())

    def activate_preview(self) -> None:
        """Called when Settings opens Advanced Month preview. Resets failed state for bounded retry."""
        self._failed_month = None
        self._load_error = ""
        self._asked_month = ""
        self.reload(fetch=True)

    @Slot()
    def retry(self) -> None:
        """Explicit user retry for failed month load."""
        self.activate_preview()

    def reload(self, fetch: bool = True) -> None:
        session = self._session()
        if session is None:
            self.clear()
            return

        account = getattr(session, "account", None)
        if account is None:
            self.clear()
            return

        account_id = str(account.get("id"))
        if self._account_id is not None and self._account_id != account_id:
            self.clear()
        self._account_id = account_id

        target_month = self._target_month()
        if not target_month:
            self.clear()
            return

        # Drop snapshot if month does not match
        if self._snapshot_month is not None and self._snapshot_month != target_month:
            self._preview_snapshot = None
            self._snapshot_month = None
            self._asked_month = ""
            self._failed_month = None

        snapshot = self._preview_snapshot
        if snapshot is None and getattr(session, "selected_month", None) == target_month:
            live_snapshot = getattr(session, "month_data", None)
            current_gen = getattr(session, "_month_gen", 0)
            live_gen = getattr(session, "_month_data_gen", None)
            gen_ok = live_gen is None or live_gen == current_gen
            if gen_ok and isinstance(live_snapshot, dict) and live_snapshot.get("month") == target_month:
                snapshot = live_snapshot
                self._preview_snapshot = snapshot
                self._snapshot_month = target_month
                self._load_error = ""
                self._failed_month = None

        if snapshot is None:
            cache = getattr(session, "_month_cache", None)
            if isinstance(cache, dict):
                cached = cache.get((account_id, target_month))
                if isinstance(cached, dict) and cached.get("month") == target_month:
                    snapshot = cached
                    self._preview_snapshot = snapshot
                    self._snapshot_month = target_month
                    self._load_error = ""
                    self._failed_month = None

        client = getattr(session, "client", None)
        can_fetch = (
            fetch
            and snapshot is None
            and client is not None
            and hasattr(client, "request")
            and self._is_preview_active()
            and self._asked_month != target_month
            and self._failed_month != target_month
        )

        if can_fetch:
            self._asked_month = target_month
            self._request_counter += 1
            gen = getattr(session, "_month_gen", 0)
            token = (account_id, target_month, self._request_counter, gen)
            self._request_token = token
            self._loading = True
            self._load_error = ""

            def is_stale(current_session: Any) -> bool:
                if token != self._request_token:
                    return True
                return bool(
                    current_session is not None and getattr(current_session, "_month_gen", 0) != token[3]
                )

            def ok(data: dict) -> None:
                current_session = self._session()
                if is_stale(current_session):
                    return
                if current_session is None:
                    self._loading = False
                    self.changed.emit()
                    return
                current_account = getattr(current_session, "account", None)
                if current_account is None or str(current_account.get("id")) != account_id:
                    self._loading = False
                    self.changed.emit()
                    return
                if not isinstance(data, dict) or data.get("month") != target_month:
                    self._loading = False
                    self.changed.emit()
                    return
                self._preview_snapshot = data
                self._snapshot_month = target_month
                self._loading = False
                self._load_error = ""
                self._failed_month = None
                self.reload(fetch=False)

            def err(error: Any) -> None:
                current_session = self._session()
                if is_stale(current_session):
                    return
                if current_session is None:
                    self._loading = False
                    self.changed.emit()
                    return
                current_account = getattr(current_session, "account", None)
                if current_account is None or str(current_account.get("id")) != account_id:
                    self._loading = False
                    self.changed.emit()
                    return
                if self._target_month() != target_month:
                    self._loading = False
                    self.changed.emit()
                    return
                self._loading = False
                self._load_error = getattr(error, "message", "Couldn't load month preview.")
                self._failed_month = target_month
                self.changed.emit()

            # A Monday start asks as it always did; the server's first day is Monday when none is named.
            first = week_start_day()
            asked = f"/api/month?month={target_month}" + (f"&first_day={first}" if first else "")
            client.request("GET", asked, None, ok, err)

        rows, names = read_cells(session, month=target_month, snapshot=snapshot)
        if rows != self._cell_rows:
            self._cell_rows = rows
            self._dates.set_rows([{key: row[key] for key in _ROLES} for row in rows])
        if names != self._weekday_names:
            self._weekday_names = names
            self._weekdays.set_rows(names)
        self.changed.emit()

    @Property(QObject, constant=True)
    def dates(self) -> QObject:
        return self._dates

    @Property(QObject, constant=True)
    def weekdays(self) -> QObject:
        return self._weekdays

    @Property(QObject, constant=True)
    def lines(self) -> QObject:
        return self._lines

    @Property("QVariantList", notify=changed)  # type: ignore[arg-type]
    def cellRows(self) -> list:
        return list(self._cell_rows)

    @Property(str, notify=changed)
    def selectedIso(self) -> str:
        return self._selected

    @Property(str, notify=changed)
    def heading(self) -> str:
        return self._heading

    @Property(bool, notify=changed)
    def barOpen(self) -> bool:
        return bool(self._selected)

    @Property(bool, notify=changed)
    def showStudyTime(self) -> bool:
        return bool(getattr(self._live, "showStudyTime", False))

    @Property(str, constant=True)
    def studyLabel(self) -> str:
        return str(getattr(self._live, "studyLabel", "Study time"))

    @Property(bool, notify=changed)
    def loading(self) -> bool:
        return self._loading

    @Property(str, notify=changed)
    def loadError(self) -> str:
        return self._load_error

    @Property(str, notify=changed)
    def error(self) -> str:
        return self._load_error

    @Property(bool, notify=changed)
    def ready(self) -> bool:
        return self._preview_snapshot is not None

    @Slot(str)
    def selectDate(self, iso: str) -> None:
        pass

    @Slot()
    def closeDate(self) -> None:
        pass

    @Slot()
    def openDay(self) -> None:
        pass

    @Slot()
    def previousMonth(self) -> None:
        pass

    @Slot()
    def nextMonth(self) -> None:
        pass

    @Slot(bool)
    def setShowStudyTime(self, on: bool) -> None:
        pass

    @Slot(str)
    def toggleDone(self, block_id: str) -> None:
        pass


class PreviewBridge(QObject):
    """The live week, with the draft's row height and colours, for the advanced page only."""

    changed = Signal()
    blocksChanged = Signal()
    homeworkChanged = Signal()

    def __init__(self, material: QObject, settings: SettingsBridge) -> None:
        super().__init__(settings)
        self.setObjectName("previewBridge")
        self._material = material
        self._settings = settings
        week = material._week  # type: ignore[attr-defined]
        week.changed.connect(self.changed)
        week.blocksChanged.connect(self.blocksChanged)
        week.homeworkChanged.connect(self.homeworkChanged)
        self._passive_week = PassiveWeekBridge(week, self)
        self._passive_day = PassiveDayBridge(material.day, self)  # type: ignore[attr-defined]
        self._passive_month = PassiveMonthBridge(material.month, self)  # type: ignore[attr-defined]

    def _week(self) -> QObject:
        return self._material._week  # type: ignore[attr-defined]

    @Property(int, notify=changed)
    def hourRow(self) -> int:
        panel = self._settings
        return hour_row_px(panel._draft_choice["density"], panel._draft)

    @Property(int, notify=changed)
    def dayHourRow(self) -> int:
        return int(self.hourRow)

    @Property("QVariantMap", notify=changed)  # type: ignore[arg-type]
    def theme(self) -> dict[str, Any]:
        return self._settings._draft_theme

    @Property(QObject, constant=True)
    def week(self) -> QObject:
        return self._passive_week

    @Property(QObject, constant=True)
    def days(self) -> QObject:
        return self._week().days  # type: ignore[attr-defined]

    @Property(QObject, constant=True)
    def hours(self) -> QObject:
        return self._week().hours  # type: ignore[attr-defined]

    @Property(QObject, constant=True)
    def blocks(self) -> QObject:
        return self._week().blocks  # type: ignore[attr-defined]

    @Property(QObject, constant=True)
    def homework(self) -> QObject:
        return self._week().homework  # type: ignore[attr-defined]

    @Property("QVariantList", notify=blocksChanged)  # type: ignore[arg-type]
    def blockRows(self) -> list[Any]:
        return self._week().blockRows  # type: ignore[attr-defined]

    @Property(int, notify=changed)
    def nowDay(self) -> int:
        return int(self._week().nowDay)  # type: ignore[attr-defined]

    @Property(int, notify=changed)
    def nowColumn(self) -> int:
        return int(self._week().nowColumn)  # type: ignore[attr-defined]

    @Property(int, notify=changed)
    def nowMinute(self) -> int:
        return int(self._week().nowMinute)  # type: ignore[attr-defined]

    @Property(int, notify=homeworkChanged)
    def homeworkCount(self) -> int:
        return int(self._week().homeworkCount)  # type: ignore[attr-defined]

    @Property(QObject, constant=True)
    def day(self) -> QObject:
        return self._passive_day

    @Property(QObject, constant=True)
    def month(self) -> QObject:
        return self._passive_month

    @Property(str, notify=changed)
    def density(self) -> str:
        return str(self._settings._draft_choice.get("density", "comfortable"))

    @Property(bool, notify=changed)
    def highContrast(self) -> bool:
        return self._settings._draft_choice.get("contrast") == "high"

    @Property(bool, notify=changed)
    def reduceMotion(self) -> bool:
        return True

    @Property(int, notify=changed)
    def daySideWidth(self) -> int:
        return int(getattr(self._material, "daySideWidth", 312))

    @Slot(int)
    def setDaySideWidth(self, width: int) -> None:
        pass


class SettingsBridge(QObject):
    """The five sections, and the advanced page that stays a draft until Done."""

    changed = Signal()
    # The Sign out button reads this on its own. A busy request must not rebuild Settings.
    busyChanged = Signal()

    def __init__(self, parent: QObject) -> None:
        super().__init__(parent)
        self.setObjectName("settingsBridge")
        self._bridge = parent
        self._window = parent._window  # type: ignore[attr-defined]
        self._section = "look"
        self._page = "sections"
        self._choice = read_material_choice(None)
        self._advanced = advanced_default()
        self._draft_choice = dict(self._choice)
        self._draft = copy.deepcopy(self._advanced)
        self._shortcuts = True
        self._letter_keys = False
        self._system_bar = False
        self._font = ""
        self._tier = ""
        self._nav_width = SETTINGS_NAV_DEFAULT
        self._saved: list[dict[str, Any]] = []
        self._study = StudyHours()
        self._school = SchoolHours()
        self._prefs_core = flexweek_engine.SettingsPrefsCore()
        self._bell = Bell(self)
        self._spotify_player = SpotifyPlayer(self)
        self._dirty = False
        self._prompt = ""
        self._notice = ""
        self._import_error = ""
        self._save_error = ""
        self._pair_code = ""
        self._pair_error = ""
        self._pair_open = False
        self._pair_gen = 0
        self._pair_seconds = 0
        self._pair_tries = 0
        self._pair_copied = False
        self._pair_starting = False
        self._pair_copy_reset = QTimer(self)
        self._pair_copy_reset.setSingleShot(True)
        self._pair_copy_reset.setInterval(2000)
        self._pair_copy_reset.timeout.connect(self._clear_pair_copied)
        # While a code is open: how long it lasts and the tries left, read once a second as the old
        # pairing sheet did.
        self._pair_status = ""
        self._pair_watch = QTimer(self)
        self._pair_watch.setInterval(PAIR_TICK_MS)
        self._pair_watch.timeout.connect(self._pair_tick)
        self._sync_busy = False
        self._clock_warning = ""
        self._sync_problem = ""
        self._sync_error_at_ms: int | None = None
        self._remove_error = ""
        self._remove_ask: dict[str, str] = {}
        self._export_text = ""
        self._ask_preset = False
        self._pending_preset = ""
        self._preview_fit = "Fit"
        self._preview_view = "week"
        self._draft_theme: dict[str, Any] = {}
        self._state: dict[str, Any] = {}
        self._preview = PreviewBridge(parent, self)
        session = getattr(self._window, "session", None)
        self._session_busy = bool(getattr(session, "busy", False))
        signal = getattr(session, "week_changed", None)
        if signal is not None:
            signal.connect(self._on_session)
        busy = getattr(session, "busy_changed", None)
        if busy is not None:
            busy.connect(self._on_busy)
        week_start_notice().changed.connect(self._on_week_start)
        # The phone list and the sync dot change on the window's own clock, so This computer is read again
        # every few seconds while it is the page on view.
        self._phones_seen: tuple = ()
        self._watch = QTimer(self)
        self._watch.setInterval(2000)
        self._watch.timeout.connect(self._watch_phones)
        self._watch.start()
        self._load_applied(keep_draft=False)

    def _watch_phones(self) -> None:
        if self._section != "sync" or self._bridge.screen != "settings":  # type: ignore[attr-defined]
            return
        rows = self._phone_rows()
        seen = (rows, self._sync_words(), self._sync_status_key(bool(rows)))
        if seen != self._phones_seen:
            self._publish()

    def leave_settings(self) -> None:
        """Invalidate any pending pairing callback and hide the pairing modal when leaving Settings."""
        self._cancel_pairing_ui()

    def _cancel_pairing_ui(self) -> None:
        """Leaving Settings hides the pop-up and clears the published code and countdown,
        like dismissing it, so the row cannot show a frozen code."""
        self._pair_gen += 1
        # A start left pending belongs to the older gen: drop the guard so a new Pair
        # works, while the late answer is still ignored as stale.
        was_starting = self._pair_starting
        self._pair_starting = False
        changed = self._pair_open or bool(self._pair_code) or bool(self._pair_status) or was_starting
        self._pair_open = False
        self._pair_code = ""
        self._pair_status = ""
        self._pair_seconds = 0
        self._pair_tries = 0
        self._pair_copied = False
        if self._pair_watch.isActive():
            self._pair_watch.stop()
        if changed:
            self._publish()

    def _clear_pair_copied(self) -> None:
        if self._pair_copied:
            self._pair_copied = False
            self._publish()

    def note_applied(self) -> None:
        """The shell re-read the look file. Keep a draft the student is still editing."""
        self._load_applied(keep_draft=self._dirty)

    def _load_applied(self, *, keep_draft: bool) -> None:
        stored = self._bridge._stored_look()  # type: ignore[attr-defined]
        self._choice = read_material_choice(stored)
        self._advanced = read_advanced(stored)
        self._shortcuts = read_shortcuts(stored)
        self._letter_keys = read_letter_keys(stored)
        self._system_bar = read_system_bar(stored)
        self._font = read_font(stored)
        self._tier = read_look_tier(stored)
        self._nav_width = read_settings_nav_width(stored)
        self._saved = read_saved_material(stored)
        if not keep_draft:
            self._draft_choice = dict(self._choice)
            self._draft = copy.deepcopy(self._advanced)
            self._dirty = False
        self._publish()

    def _on_session(self) -> None:
        try:
            self._publish()
        except OSError, KeyError, ValueError:
            return

    def _on_busy(self, busy: bool) -> None:
        busy = bool(busy)
        if busy == self._session_busy:
            return
        self._session_busy = busy
        self.busyChanged.emit()

    @Property(bool, notify=busyChanged)
    def sessionBusy(self) -> bool:
        return self._session_busy

    def clear_account(self) -> None:
        """Drop this account's Settings drafts and notices. The next sign-in reads its own."""
        leftover = (
            self._section != "look"
            or self._page != "sections"
            or bool(self._unsaved)
            or bool(self._notice)
            or bool(self._spotify_error)
            or bool(self._sync_problem)
            or bool(self._remove_ask)
            or self._study.dirty
            or self._school.dirty
        )
        self._section = "look"
        self._page = "sections"
        self._unsaved = {}
        self._failed_at = 0
        self._notice = ""
        self._spotify_error = ""
        self._sync_problem = ""
        self._remove_ask = {}
        self._study.dirty = False
        self._school.dirty = False
        if leftover:
            self._publish()

    def _worn_dark(self) -> bool:
        from desktop.native.material.host import appearance_of

        mode, _contrast = appearance_of(self._window)
        return mode == "dark"

    def _colours(self, choice: dict[str, str]) -> dict[str, str]:
        mode = mode_of(choice, self._worn_dark())
        try:
            colours = scheme(choice["preset"], mode, choice["contrast"])
            return accented(
                colours, read_accent(_prefs_of(self._window)), choice["preset"], mode, choice["contrast"]
            )
        except KeyError, ValueError, OSError:
            try:
                return scheme(DEFAULT_PRESET, "light", DEFAULT_CONTRAST)
            except KeyError, ValueError, OSError:
                return {}

    def _mark_draft(self) -> None:
        self._dirty = True
        self._notice = ""
        self._publish()

    def _publish(self) -> None:
        self._draft_theme = self._make_theme(self._draft_choice, self._draft)
        self._state = self._build()
        self.changed.emit()
        self._preview.changed.emit()

    def _make_theme(self, choice: dict[str, str], advanced: dict[str, Any]) -> dict[str, Any]:
        colours = self._colours(choice)
        if not colours:
            return dict(self._draft_theme or {})
        reduced = advanced.get("motion") == "Off" or bool(self._bridge.reduceMotion)  # type: ignore[attr-defined]
        chips = _prefs_of(self._window).get("accent_chips") is True
        base = theme_object(colours, choice["density"], reduced, choice["contrast"] == "high", chips)
        return dress_theme(base, advanced, choice["preset"], self._font)

    def _build(self) -> dict[str, Any]:
        saved_prefs = _prefs_of(self._window)
        prefs = json.loads(self._prefs_core.effective_prefs_json(json.dumps(saved_prefs)))
        draft = self._draft
        choice = self._draft_choice
        worn = self._worn_dark()
        swatches = []
        for name in PRESETS:
            try:
                colours = scheme(name, resolved_mode(self._choice["mode"], worn), self._choice["contrast"])
            except KeyError:
                continue
            swatches.append(
                {
                    "name": name,
                    "primary": colours["primary"],
                    "tertiary": colours["tertiary"],
                    "secondaryContainer": colours["secondaryContainer"],
                    "primaryContainer": colours["primaryContainer"],
                }
            )
        prefs_state = json.loads(
            self._prefs_core.build_prefs_state(
                json.dumps(saved_prefs),
                self._study._core,
                self._school._core,
                json.dumps(self._school_block()),
                _caps_json(),
                week_starts_on(),
                self._this_week(),
                json.dumps(getattr(getattr(self._window, "session", None), "reminder_limits", None)),
                VERSION,
                CHANNEL,
            )
        )
        self._study._sync()
        accent = read_accent(prefs)
        preset = self._choice["preset"]
        phones = self._phone_names()
        phone_rows = self._phone_rows()
        sync_words = self._sync_words()
        sync_key = self._sync_status_key(bool(phone_rows))
        sync_word, sync_tone = SYNC_STATUS_LABELS.get(sync_key, ("Not linked", "muted"))
        self._phones_seen = (phone_rows, sync_words, sync_key)
        problems = self._problem_rows()
        session = getattr(self._window, "session", None)
        account = getattr(session, "account", None) or {}
        return {
            "section": self._section,
            "page": self._page,
            "navWidth": self._nav_width,
            "preset": self._choice["preset"],
            "mode": self._choice["mode"],
            "contrast": self._choice["contrast"],
            "density": self._choice["density"],
            "draftPreset": choice["preset"],
            "draftMode": choice["mode"],
            "draftContrast": choice["contrast"],
            "draftDensity": choice["density"],
            "swatches": swatches,
            **prefs_state,
            "accent": accent,
            "accentChoices": [{"label": ACCENT_LABELS[name], "value": name} for name in ACCENTS],
            "accentLocked": preset in ACCENT_LOCKED,
            "font": shown_font(preset, self._font),
            "fontChoices": [{"label": FONT_LABELS[name], "value": name} for name in FONTS],
            "oneMode": ONE_MODE.get(preset, ""),
            "shortcuts": self._shortcuts,
            "letters": self._letter_keys,
            "systemBar": self._system_bar,
            "developerBuilds": self._window._updates.get("developer_builds") is True,
            "developerBuildsOffered": offers_developer_builds(install_kind()),
            "feedbackAvailable": feedback.available(),
            "accountName": str(account.get("username") or ""),
            "pairCode": self._pair_code,
            "pairStatus": self._pair_status,
            "pairError": self._pair_error,
            "pairOpen": self._pair_open and bool(self._pair_code),
            "pairSeconds": self._pair_seconds,
            "pairFraction": max(0.0, min(1.0, self._pair_seconds / float(PAIR_TTL_SECONDS))),
            "pairTries": self._pair_tries,
            "pairCopied": self._pair_copied,
            "pairStarting": self._pair_starting,
            "phones": phones,
            "phoneRows": phone_rows,
            "syncWords": sync_words,
            "syncStatusKey": sync_key,
            "syncStatusWord": sync_word,
            "syncStatusTone": sync_tone,
            "syncBusy": self._sync_busy,
            "canSync": self._sync_service() is not None and bool(phone_rows),
            "clockWarning": self._clock_warning,
            "syncProblem": self._sync_problem,
            "removeError": self._remove_error,
            "relayNote": RELAY_SENTENCE,
            "askRemove": bool(self._remove_ask),
            "removeName": self._remove_ask.get("name", ""),
            "corner": 12 if draft["corner"] is None else draft["corner"],
            "hour": hour_row_px(choice["density"], draft),
            "padding": 6 if draft["padding"] is None else draft["padding"],
            "shadow": 0 if draft["shadow"] is None else draft["shadow"],
            "scale": draft["scale"],
            "tier": self._tier or "simple",
            "draftOneMode": ONE_MODE.get(choice["preset"], ""),
            "cornerShape": _corner_shape(draft["corner"]),
            "textSize": (
                "larger"
                if (draft.get("scale") or self._advanced.get("scale") or 1.0) >= 1.5
                else (
                    "large"
                    if (draft.get("scale") or self._advanced.get("scale") or 1.0) >= 1.2
                    else (
                        "small"
                        if (draft.get("scale") or self._advanced.get("scale") or 1.0) <= 0.92
                        else "normal"
                    )
                )
            ),
            "draftMotion": draft["motion"],
            "block": draft["block"],
            "lines": draft["lines"],
            "rail": draft["rail"],
            "today": draft["today"],
            "times": draft["times"],
            "lengths": draft["lengths"],
            "now": draft["now"] or "",
            "catSchool": (draft["cat"] or {}).get("school") or "",
            "catSports": (draft["cat"] or {}).get("sports") or "",
            "catStudy": (draft["cat"] or {}).get("study") or "",
            "catHomework": (draft["cat"] or {}).get("homework") or "",
            "problems": problems,
            "previewFit": self._preview_fit,
            "previewView": self._preview_view,
            "exportText": self._export_text,
            "importError": self._import_error,
            "saveError": self._save_error,
            "notice": self._notice,
            "prompt": self._prompt,
            "askPreset": self._ask_preset,
            "pendingPreset": self._pending_preset,
            "savedNames": [item["name"] for item in self._saved],
            "dirty": self._dirty,
        }

    def _reminder_limits(self) -> str:
        """The server's two reminder-limit sentences, as the Widgets Alerts page showed them."""
        found = getattr(getattr(self._window, "session", None), "reminder_limits", None)
        return str(flexweek_engine.settings_reminder_limits(json.dumps(found)))

    def _problem_rows(self) -> list[dict[str, Any]]:
        mode = mode_of(self._draft_choice, self._worn_dark())
        return [
            {"words": item["words"], "role": item["role"], "ratio": item["ratio"]}
            for item in reading_problems(mode, self._draft)
        ]

    def _phone_names(self) -> list[str]:
        found = getattr(self._window, "_linked_phones", None)
        if not callable(found):
            return []
        try:
            rows = found() or []
        except Exception:
            return []
        names: list[str] = []
        for row in rows:
            if isinstance(row, dict):
                names.append(str(row.get("name") or "Phone"))
        return names

    def _sync_service(self) -> Any:
        host = getattr(self._window, "_sync_host", None)
        return getattr(host, "service", None)

    def _phone_rows(self) -> list[dict[str, str]]:
        """Each linked phone with when it last synced, as the Widgets Devices card said it."""
        found = getattr(self._window, "_linked_phones", None)
        if not callable(found):
            return []
        try:
            rows = found() or []
        except Exception:
            return []
        now_ms = int(self._window.session.now_ms())
        shown: list[dict[str, str]] = []
        for row in rows:
            if isinstance(row, dict):
                shown.append(
                    {
                        "id": str(row.get("device_id") or ""),
                        "name": str(row.get("name") or "Phone"),
                        "seen": seen_words(row.get("last_seen"), now_ms),
                    }
                )
        return shown

    def _sync_words(self) -> str:
        """The status the Widgets dot's tooltip gave: waiting, syncing, synced or could not reach."""
        service = getattr(self._window, "_sync", None)
        if service is None:
            return ""
        try:
            return DOT_WORDS[sync_state(service.status(), bool(self._phone_rows()))]
        except Exception:
            return ""

    def _live_sync_status(self) -> dict[str, Any] | None:
        service = getattr(self._window, "_sync", None)
        if service is None:
            return None
        try:
            raw = service.status()
            return raw if isinstance(raw, dict) else None
        except Exception:
            return None

    def _sync_status_key(self, linked: bool) -> str:
        """Short sync status key derived from live sync service state, clearing stale manual errors once a
        newer sync succeeds."""
        if not linked:
            return "off"
        status = self._live_sync_status()
        if status is not None:
            last_sync_ms = status.get("last_sync_ms")
            if (
                self._sync_problem
                and not status.get("last_error")
                and last_sync_ms is not None
                and (self._sync_error_at_ms is None or int(last_sync_ms) > self._sync_error_at_ms)
            ):
                self._sync_problem = ""
                self._sync_error_at_ms = None
            if self._sync_busy or status.get("syncing"):
                return "syncing"
            if status.get("last_error") or self._sync_problem:
                return "problem"
            return sync_state(status, linked)
        if self._sync_busy:
            return "syncing"
        if self._sync_problem:
            return "problem"
        return "idle"

    @Slot()
    def syncNow(self) -> None:
        if self._sync_service() is None or self._sync_busy:
            return
        self._sync_busy = True
        self._publish()
        self._window.session.sync_linked_phones(self._synced)

    def _synced(self, rows: list | None, problem: Exception | None) -> None:
        self._sync_busy = False
        status = self._live_sync_status()
        seen_ms = status.get("last_sync_ms") if status is not None else None
        if problem is not None:
            self._sync_problem = f"Sync failed: {problem}"
            self._sync_error_at_ms = int(seen_ms) if seen_ms is not None else None
            self._clock_warning = ""
            self._publish()
            return
        skewed = sum(
            row[1].get("clock_skewed", 0) for row in rows or [] if row[1] is not None and row[2] is None
        )
        self._clock_warning = clock_warning_words(skewed)
        if any(row[2] is not None for row in rows or []):
            self._sync_problem = UNREACHABLE_WORDS
            self._sync_error_at_ms = int(seen_ms) if seen_ms is not None else None
        else:
            self._sync_problem = ""
            self._sync_error_at_ms = None
        self._publish()

    @Slot(str)
    def askRemovePhone(self, device_id: str) -> None:
        row = next((item for item in self._phone_rows() if item["id"] == device_id), None)
        if row is None:
            return
        self._remove_ask = {"id": device_id, "name": row["name"]}
        self._publish()

    @Slot(str)
    def answerRemovePhone(self, choice: str) -> None:
        ask, self._remove_ask = self._remove_ask, {}
        if choice != "remove" or not ask:
            self._publish()
            return

        def gone(_answer: Any, problem: Exception | None) -> None:
            self._remove_error = f"Could not remove {ask['name']}: {problem}" if problem is not None else ""
            self._window._sync_tick()  # type: ignore[attr-defined]
            self._publish()

        self._window.session.unlink_phone(ask["id"], gone)
        self._publish()

    @property
    def _unsaved(self) -> dict[str, Any]:
        return dict(json.loads(self._prefs_core.unsaved_json()))

    @_unsaved.setter
    def _unsaved(self, value: dict[str, Any]) -> None:
        self._prefs_core.set_unsaved_json(json.dumps(value))

    @property
    def _write_seq(self) -> int:
        return int(self._prefs_core.write_seq)

    @_write_seq.setter
    def _write_seq(self, value: int) -> None:
        self._prefs_core.write_seq = int(value)

    @property
    def _failed_at(self) -> int:
        return int(self._prefs_core.failed_at)

    @_failed_at.setter
    def _failed_at(self, value: int) -> None:
        self._prefs_core.failed_at = int(value)

    @property
    def _timer_custom(self) -> bool:
        return bool(self._prefs_core.timer_custom)

    @_timer_custom.setter
    def _timer_custom(self, value: bool) -> None:
        self._prefs_core.timer_custom = bool(value)

    @property
    def _timer_note(self) -> str:
        return str(self._prefs_core.timer_note)

    @_timer_note.setter
    def _timer_note(self, value: str) -> None:
        self._prefs_core.timer_note = str(value)

    @property
    def _spotify_error(self) -> str:
        return str(self._prefs_core.spotify_error)

    @_spotify_error.setter
    def _spotify_error(self, value: str) -> None:
        self._prefs_core.spotify_error = str(value)

    def _apply_write_finish(self, result: dict[str, Any]) -> None:
        login = result["applyLogin"]
        if login is not None:
            self._window._apply_start_at_login(login)
        {True: self._bridge.refresh, False: _noop}[result["refresh"]]()  # type: ignore[attr-defined]
        notice = result["notice"]
        if notice is not None:
            self._notice = str(notice)
        self._publish()

    def _after_write_dispatch(self, accepted: Any, updates_json: str) -> None:
        notice = self._prefs_core.after_dispatch(bool(accepted), updates_json)
        if notice is not None:
            self._notice = str(notice)
        self._publish()

    def _apply_font(self, name: str) -> None:
        self._font = name
        self._notice = ""
        self._commit()

    def _apply_pref(self, action_json: str) -> None:
        action = json.loads(action_json)
        notice = action["notice"]
        if notice is not None:
            self._notice = str(notice)
        {
            "noop": _noop,
            "publish": self._publish,
            "write": lambda: self._write(action["updates"], login=action["login"]),
            "font": lambda: self._apply_font(action["font"]),
            "week_start": lambda: save_week_starts_on(action["weekStart"]),
        }[action["kind"]]()

    def _write(self, updates: dict[str, Any], *, login: bool | None = None) -> None:
        session = self._window.session
        updates_json = json.dumps(updates)
        seq = self._prefs_core.begin_write(updates_json)

        def then(ok: bool) -> None:
            result = json.loads(self._prefs_core.finish_write(seq, updates_json, bool(ok), login))
            self._apply_write_finish(result)

        accepted = session.save_preferences(updates, then)
        self._after_write_dispatch(accepted, updates_json)

    def _commit(self) -> None:
        path = self._window._look_path()
        material = pack_material(
            self._choice,
            self._advanced,
            self._shortcuts,
            self._letter_keys,
            self._saved,
            self._font,
            self._tier,
            day_side_width=int(getattr(self._bridge, "daySideWidth", 312)),
            settings_nav_width=self._nav_width,
            system_bar=self._system_bar,
        )
        store_material(path, material)
        self._bridge._shortcuts = self._shortcuts  # type: ignore[attr-defined]
        self._bridge._letter_keys = self._letter_keys  # type: ignore[attr-defined]
        self._bridge.reload_material()  # type: ignore[attr-defined]

    def _set_choice(self, **parts: str) -> None:
        self._choice.update(parts)
        if not self._dirty:
            self._draft_choice.update(parts)
        self._notice = ""
        self._commit()

    @Property("QVariantMap", notify=changed)  # type: ignore[arg-type]
    def state(self) -> dict[str, Any]:
        return self._state

    @Property(str, notify=changed)
    def page(self) -> str:
        return self._page

    @Property(bool, notify=changed)
    def promptOpen(self) -> bool:
        pair_visible = (
            self._pair_open
            and bool(self._pair_code)
            and self._bridge.screen == "settings"  # type: ignore[attr-defined]
            and self._section == "sync"
            and self._page == "sections"
        )
        return bool(self._prompt) or self._ask_preset or bool(self._remove_ask) or pair_visible

    @Slot(int)
    def setNavWidth(self, width: int) -> None:
        low, high = SETTINGS_NAV_RANGE
        clamped = max(low, min(high, int(width)))
        if clamped == self._nav_width:
            return
        self._nav_width = clamped
        path = self._window._look_path()
        kept = kept_material(path)
        if kept is not None:
            store_material(path, {**kept, "settingsNavWidth": clamped})
        else:
            self._commit()
            return
        self._publish()

    @Property("QVariantMap", notify=changed)  # type: ignore[arg-type]
    def draftTheme(self) -> dict[str, Any]:
        return self._draft_theme

    @Property(QObject, constant=True)
    def preview(self) -> QObject:
        return self._preview

    @Slot(str)
    def setSection(self, name: str) -> None:
        if name not in SECTIONS:
            return
        if name != "sync":
            self._pair_gen += 1
            self._pair_open = False
            self._pair_starting = False
            if self._pair_watch.isActive():
                self._pair_watch.stop()
        self._section = name
        self._page = "sections"
        self._prompt = ""
        self._publish()

    @Slot()
    def openAdvanced(self) -> None:
        self._pair_gen += 1
        self._pair_open = False
        self._pair_starting = False
        if self._pair_watch.isActive():
            self._pair_watch.stop()
        self._draft_choice = dict(self._choice)
        self._draft = copy.deepcopy(self._advanced)
        self._dirty = False
        self._page = "advanced"
        self._prompt = ""
        self._import_error = ""
        self._save_error = ""
        if self._preview_view == "month" and hasattr(self, "_preview"):
            month_bridge = getattr(self._preview, "_passive_month", None)
            if month_bridge is not None and hasattr(month_bridge, "activate_preview"):
                month_bridge.activate_preview()
        self._publish()

    @Slot()
    def closeAdvanced(self) -> None:
        dropped = self._dirty
        self._page = "sections"
        self._dirty = False
        self._prompt = ""
        self._draft_choice = dict(self._choice)
        self._draft = copy.deepcopy(self._advanced)
        if dropped:
            self._notice = "Your advanced changes aren't applied yet. Choose Done to apply them."
        self._publish()

    @Slot(str)
    def setPreset(self, name: str) -> None:
        if name not in PRESETS or name == self._choice["preset"]:
            return
        if advanced_overrides(self._advanced):
            self._pending_preset = name
            self._ask_preset = True
            self._publish()
            return
        self._apply_preset(name, keep=True)

    @Slot(str)
    def answerPreset(self, choice: str) -> None:
        name = self._pending_preset
        self._ask_preset = False
        self._pending_preset = ""
        if name and choice in ("keep", "discard"):
            self._apply_preset(name, keep=choice == "keep")
            return
        self._publish()

    def _apply_preset(self, name: str, *, keep: bool) -> None:
        self._choice["preset"] = name
        self._draft_choice["preset"] = name
        if not keep:
            scale = self._advanced.get("scale")
            self._advanced = advanced_default()
            self._draft = advanced_default()
            if scale is not None:
                self._advanced["scale"] = scale
                self._draft["scale"] = scale
            self._dirty = False
        self._commit()

    @Slot(str)
    def setMode(self, mode: str) -> None:
        if mode in SAVED_MODES:
            self._set_choice(mode=mode)

    @Slot(str)
    def setContrast(self, contrast: str) -> None:
        if contrast in ("std", "high"):
            self._set_choice(contrast=contrast)

    @Slot(str)
    def setDensity(self, density: str) -> None:
        if density in ("comfortable", "compact"):
            self._set_choice(density=density)

    @Slot(str)
    def setTextSize(self, size: str) -> None:
        val = TEXT_SIZES.get(size)
        if val is None:
            try:
                val = float(size)
            except ValueError:
                return
        number = _float_in(val, SCALE_RANGE)
        if number is None:
            return
        self._advanced["scale"] = number
        self._draft["scale"] = number
        self._commit()

    # The Advanced page's Simple tier edits the same draft as its other tiers, so Done applies the lot and
    # Back drops it. Its preset, mode and row size are the draft's own choice.
    @Slot(str)
    def setDraftPreset(self, name: str) -> None:
        if name in PRESETS:
            self._draft_choice["preset"] = name
            self._mark_draft()

    @Slot(str)
    def setDraftMode(self, mode: str) -> None:
        if mode in SAVED_MODES:
            self._draft_choice["mode"] = mode
            self._mark_draft()

    @Slot(str)
    def setDraftDensity(self, density: str) -> None:
        if density in ("comfortable", "compact"):
            self._draft_choice["density"] = density
            self._mark_draft()

    @Slot(str)
    def setDraftTextSize(self, size: str) -> None:
        number = _float_in(TEXT_SIZES.get(size), SCALE_RANGE)
        if number is not None:
            self._draft["scale"] = number
            self._mark_draft()

    @Slot(str)
    def setCornerShape(self, shape: str) -> None:
        if shape in CORNER_SHAPES:
            self._draft["corner"] = CORNER_SHAPES[shape]
            self._mark_draft()

    @Slot(str)
    def setLookTier(self, tier: str) -> None:
        """Simple, More or All. It only changes which controls show: no value moves. It is kept on this
        computer in the look file."""
        if tier not in LOOK_TIERS or tier == self._tier:
            return
        self._tier = tier
        self._store_tier()
        self._publish()

    def seed_look_tier(self, tier: str) -> None:
        """Setup read as power: the Advanced page starts on `tier`, unless a tier was already chosen."""
        if tier in LOOK_TIERS and not self._tier:
            self._tier = tier
            self._store_tier()
            self._publish()

    def _store_tier(self) -> None:
        path = self._window._look_path()
        kept = kept_material(path)
        if kept is None:
            self._commit()
            return
        store_material(path, {**kept, "lookTier": self._tier})

    def apply_setup_look(self, **parts: str) -> None:
        """Setup's look cards: applied and kept now, as the Look section does, with no question asked."""
        preset = parts.get("preset")
        if preset in PRESETS and preset != self._choice["preset"]:
            self._apply_preset(preset, keep=True)
        rest = {
            key: value
            for key, value in parts.items()
            if (key == "mode" and value in SAVED_MODES) or (key == "density" and value in DENSITY_CHOICES)
        }
        if rest:
            self._set_choice(**rest)

    @Slot(bool)
    def setClock(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_clock(bool(on)))

    @Slot(str)
    def setFocusAudio(self, value: str) -> None:
        self._apply_pref(self._prefs_core.set_focus_audio(value))

    @Slot(str)
    def setSpotify(self, text: str) -> None:
        self._apply_pref(self._prefs_core.set_spotify(text))

    @Slot(str)
    def setReminder(self, value: str) -> None:
        self._apply_pref(self._prefs_core.set_reminder(value))

    @Slot(int)
    def setReminderLead(self, minutes: int) -> None:
        self._apply_pref(self._prefs_core.set_reminder_lead(minutes))

    def _round_to_grid(self, updates: dict[str, Any], prefs: dict[str, Any]) -> bool:
        """Splitting needs 15-minute lengths (the backend refuses others). Puts the rounded ones in
        `updates` and says whether any moved."""
        moved, rounded_json = flexweek_engine.settings_round_to_grid(
            json.dumps(updates), json.dumps(prefs)
        )
        updates.update(json.loads(rounded_json))
        return bool(moved)

    @Slot(str)
    def setTimerPreset(self, value: str) -> None:
        self._apply_pref(self._prefs_core.set_timer_preset(value))

    @Slot(str, int)
    def setTimerLength(self, key: str, value: int) -> None:
        """One length of the Custom timer. A value outside the backend's range, or off the 15-minute
        grid while splitting is on, is refused and what was saved stays."""
        self._apply_pref(
            self._prefs_core.set_timer_length(key, value, json.dumps(_prefs_of(self._window)))
        )

    @Slot(bool)
    def setAutoSplit(self, on: bool) -> None:
        # Updates auto_split_pomodoro and rounds timer lengths to 15 minutes when turned on.
        self._apply_pref(self._prefs_core.set_auto_split(bool(on), json.dumps(_prefs_of(self._window))))

    @Slot(bool)
    def setAutoComplete(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_bool_field("focus_auto_complete", bool(on)))

    @Slot(bool)
    def setAutoMute(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_bool_field("focus_auto_mute", bool(on)))

    @Slot(bool)
    def setReminderSound(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_bool_field("reminder_sound", bool(on)))

    @Slot(str)
    def setTone(self, value: str) -> None:
        self._apply_pref(self._prefs_core.set_tone(value))

    @Slot(str)
    def openAlarm(self, alarm_id: str) -> None:
        """Add (an empty id) or edit an alarm. The sheet is the shared one over every screen."""
        self._bridge.sheets.openAlarm(alarm_id)  # type: ignore[attr-defined]

    @Slot()
    def playTone(self) -> None:
        """Test play: the chosen tone at the saved volume. Spotify plays its link, and the built-in
        chime when no link plays. Silent under FLEXWEEK_SILENT, as every Bell is."""
        plan = json.loads(flexweek_engine.settings_play_tone_plan(json.dumps(_prefs_of(self._window))))
        link = plan["spotifyLink"]
        if link is not None and self._spotify_player.play(str(link)):
            return
        if not self._bell.once(str(plan["bellTone"]), int(plan["volume"])):
            self._notice = str(plan["noSoundNotice"])
            self._publish()

    @Slot(bool)
    def setDnd(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_bool_field("reminder_dnd_override", bool(on)))

    @Slot(int)
    def setVolume(self, value: int) -> None:
        self._apply_pref(self._prefs_core.set_volume(value))

    @Slot(bool)
    def setEndChime(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_bool_field("end_chime", bool(on)))

    @Slot(bool)
    def setTray(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_bool_field("tray_notifications", bool(on)))

    @Slot(str)
    def setAccent(self, name: str) -> None:
        self._apply_pref(self._prefs_core.set_accent(name))

    @Slot(bool)
    def setAccentChips(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_bool_field("accent_chips", bool(on)))

    @Slot(str)
    def setFont(self, name: str) -> None:
        self._apply_pref(self._prefs_core.set_font(name))

    # Study hours and School hours. Each is a draft until its Save, as the Widgets dialogs are.
    def _school_block(self) -> dict[str, Any] | None:
        repeats = getattr(getattr(self._window, "session", None), "repeats", None)
        return json.loads(flexweek_engine.settings_school_block(json.dumps(repeats)))

    def _this_week(self) -> str:
        """'This week: no School on Wednesday.' for the usual School, or ''."""
        session = getattr(self._window, "session", None)
        if session is None:
            return ""
        return str(
            flexweek_engine.settings_this_week_line(
                json.dumps(getattr(session, "blocks", None)),
                json.dumps(getattr(session, "repeats", None)),
                json.dumps(_prefs_of(self._window)),
                getattr(session, "week_start", None),
            )
        )

    def _redraw_study(self) -> None:
        self._publish()

    @Slot(str)
    def addWorkPreset(self, name: str) -> None:
        {True: self._redraw_study, False: _noop}[self._study.add_preset(name)]()

    @Slot()
    def addWorkCustom(self) -> None:
        self._study.add_window()
        self._redraw_study()

    @Slot(int)
    def removeWorkWindow(self, index: int) -> None:
        self._study.remove(self._study.windows, index)
        self._redraw_study()

    @Slot(int, int)
    def toggleWorkDay(self, index: int, day: int) -> None:
        self._study.toggle_day(self._study.windows, index, day)
        self._redraw_study()

    @Slot(int, str)
    def setWorkStart(self, index: int, text: str) -> None:
        self._study.set_time(self._study.windows, index, "start", text)
        self._redraw_study()

    @Slot(int, str)
    def setWorkEnd(self, index: int, text: str) -> None:
        self._study.set_time(self._study.windows, index, "end", text)
        self._redraw_study()

    @Slot(int, str)
    def setWorkSubject(self, index: int, text: str) -> None:
        self._study.set_text(self._study.windows, index, "subject", text)
        self._redraw_study()

    @Slot()
    def addProtected(self) -> None:
        self._study.add_protected()
        self._redraw_study()

    @Slot(int)
    def removeProtected(self, index: int) -> None:
        self._study.remove(self._study.protected_rows, index)
        self._redraw_study()

    @Slot(int, int)
    def toggleProtectedDay(self, index: int, day: int) -> None:
        self._study.toggle_day(self._study.protected_rows, index, day)
        self._redraw_study()

    @Slot(int, str)
    def setProtectedStart(self, index: int, text: str) -> None:
        self._study.set_time(self._study.protected_rows, index, "start", text)
        self._redraw_study()

    @Slot(int, str)
    def setProtectedEnd(self, index: int, text: str) -> None:
        self._study.set_time(self._study.protected_rows, index, "end", text)
        self._redraw_study()

    @Slot(int, str)
    def setProtectedTitle(self, index: int, text: str) -> None:
        self._study.set_text(self._study.protected_rows, index, "title", text)
        self._redraw_study()

    @Slot(int, str)
    def setProtectedKind(self, index: int, kind: str) -> None:
        self._study.set_kind(index, kind)
        self._redraw_study()

    def _run_study_save(self, plan: dict[str, Any]) -> None:
        ok = self._window.session.save_availability(plan["protected"], plan["cutoff"], plan["windows"])
        self._study._core.after_save(bool(ok))
        self._publish()

    @Slot()
    def saveStudyHours(self) -> None:
        plan = json.loads(
            self._prefs_core.prepare_save_study_hours(
                self._study._core, json.dumps(_prefs_of(self._window))
            )
        )
        {"error": self._publish, "save": lambda: self._run_study_save(plan)}[plan["kind"]]()

    @Slot()
    def discardStudyHours(self) -> None:
        self._study.load(_prefs_of(self._window))
        self._publish()

    @Slot(int)
    def toggleSchoolDay(self, day: int) -> None:
        self._school.toggle_day(day)
        self._publish()

    @Slot(str)
    def setSchoolStart(self, text: str) -> None:
        self._school.set_time("start", text)
        self._publish()

    @Slot(str)
    def setSchoolEnd(self, text: str) -> None:
        self._school.set_time("end", text)
        self._publish()

    @Slot()
    def discardSchoolHours(self) -> None:
        self._school.load(self._school_block())
        self._publish()

    def _fail_school_save(self, error: str) -> None:
        self._school.error = error
        self._publish()

    def _clean_school_save(self) -> None:
        self._school.dirty = False
        self._publish()

    def _finish_school_delete(self, notice: str) -> None:
        self._window.session.save()
        self._window._set_notice(notice, "", None)
        self._clean_school_save()

    def _delete_school_hours(self, plan: dict[str, Any]) -> None:
        applied = bool(self._window._apply_standing(plan["repeats"], plan["label"]))
        {True: lambda: self._finish_school_delete(plan["notice"]), False: _noop}[applied]()

    def _apply_school_save(self, plan: dict[str, Any]) -> None:
        self._school.dirty = False
        self._window._save_standing(
            plan["repeats"],
            plan["label"],
            lambda: self._window._set_notice(plan["notice"], "", None),
        )
        self._publish()

    @Slot()
    def saveSchoolHours(self) -> None:
        """School's days and times every week, saved from this week on as the Widgets dialog saves
        them. No day ticked takes School off the calendar."""
        plan = json.loads(
            flexweek_engine.settings_save_school_hours_plan(
                self._school._core, json.dumps(self._window.session.repeats)
            )
        )
        {
            "error": lambda: self._fail_school_save(plan["error"]),
            "noop_clean": self._clean_school_save,
            "delete": lambda: self._delete_school_hours(plan),
            "save": lambda: self._apply_school_save(plan),
        }[plan["kind"]]()

    @Slot(bool)
    def setSplit(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_split(bool(on), _caps_json()))

    @Slot(str)
    def setCutoff(self, value: str) -> None:
        self._apply_pref(self._prefs_core.set_cutoff(value))

    @Slot(int)
    def setBuffer(self, minutes: int) -> None:
        self._apply_pref(self._prefs_core.set_buffer(int(minutes), _caps_json()))

    @Slot(str)
    def setWeekStart(self, value: str) -> None:  # noqa: N802 — QML slot
        """Kept on this computer, like Widgets Settings' own row; the notice redraws every screen."""
        self._apply_pref(self._prefs_core.set_week_start(value))

    def _on_week_start(self, _value: str) -> None:
        self._publish()

    @Slot(int)
    def setDragStep(self, minutes: int) -> None:
        self._apply_pref(self._prefs_core.set_drag_step(int(minutes)))

    @Slot(bool)
    def setUrgent(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_urgent(bool(on), _caps_json()))

    @Slot(bool)
    def setWeekendFree(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_weekend_free(bool(on), _caps_json()))

    @Slot(bool)
    def setShowWeekends(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_show_weekends(bool(on), _caps_json()))

    @Slot(bool)
    def setStartAtLogin(self, on: bool) -> None:
        self._apply_pref(self._prefs_core.set_start_at_login(bool(on)))

    @Slot(str)
    def setAnimations(self, value: str) -> None:
        self._apply_pref(self._prefs_core.set_animations(value))

    @Slot(str)
    def setOpenOn(self, value: str) -> None:
        self._apply_pref(self._prefs_core.set_open_on(value))

    @Slot(str)
    def setPlanningStyle(self, value: str) -> None:
        self._apply_pref(self._prefs_core.set_planning_style(value))

    @Slot(bool)
    def setShortcuts(self, on: bool) -> None:
        self._shortcuts = bool(on)
        self._bridge._shortcuts = self._shortcuts  # type: ignore[attr-defined]
        self._bridge.changed.emit()  # type: ignore[attr-defined]
        self._commit()

    @Slot(bool)
    def setLetterKeys(self, on: bool) -> None:  # noqa: N802 - the name QML calls
        self._letter_keys = bool(on)
        self._bridge._letter_keys = self._letter_keys  # type: ignore[attr-defined]
        self._bridge.changed.emit()  # type: ignore[attr-defined]
        self._commit()

    @Slot(bool)
    def setSystemBar(self, on: bool) -> None:  # noqa: N802 - the name QML calls
        """Saved now; the window frame changes the next time FlexWeek starts."""
        self._system_bar = bool(on)
        self._commit()

    def _set_optional_int(self, key: str, value: float, bounds: tuple[int, int]) -> None:
        if isinstance(value, bool):
            return
        if value < 0:
            self._draft[key] = None
        else:
            number = int(round(value))
            low, high = bounds
            if not low <= number <= high:
                return
            self._draft[key] = number
        self._mark_draft()

    @Slot(float)
    def setCorner(self, value: float) -> None:
        self._set_optional_int("corner", value, CORNER_RANGE)

    @Slot(float)
    def setHour(self, value: float) -> None:
        self._set_optional_int("hour", value, HOUR_RANGE)

    @Slot(float)
    def setPadding(self, value: float) -> None:
        self._set_optional_int("padding", value, PAD_RANGE)

    @Slot(float)
    def setShadow(self, value: float) -> None:
        self._set_optional_int("shadow", value, SHADOW_RANGE)

    @Slot(float)
    def setScale(self, value: float) -> None:
        number = _float_in(value, SCALE_RANGE)
        if number is None:
            return
        self._draft["scale"] = number
        self._mark_draft()

    @Slot(str)
    def setMotion(self, value: str) -> None:
        if value in MOTION_SPEEDS:
            self._draft["motion"] = value
            self._mark_draft()

    @Slot(str)
    def setBlock(self, value: str) -> None:
        if value in BLOCK_STYLES:
            self._draft["block"] = value
            self._mark_draft()

    @Slot(str)
    def setLines(self, value: str) -> None:
        if value in HOUR_LINES:
            self._draft["lines"] = value
            self._mark_draft()

    @Slot(bool)
    def setRail(self, on: bool) -> None:
        self._draft["rail"] = bool(on)
        self._mark_draft()

    @Slot(bool)
    def setToday(self, on: bool) -> None:
        self._draft["today"] = bool(on)
        self._mark_draft()

    @Slot(bool)
    def setTimes(self, on: bool) -> None:
        self._draft["times"] = bool(on)
        self._mark_draft()

    @Slot(bool)
    def setLengths(self, on: bool) -> None:
        self._draft["lengths"] = bool(on)
        self._mark_draft()

    @Slot(str)
    def setNow(self, text: str) -> None:
        if text.strip() == "":
            self._draft["now"] = None
            self._mark_draft()
            return
        colour = _hex(text.strip())
        if colour is None:
            self._notice = "Use a colour like #1a1c20."
            self._publish()
            return
        self._draft["now"] = colour
        self._mark_draft()

    @Slot(str, str)
    def setCategory(self, key: str, text: str) -> None:
        if key not in CATEGORY_KEYS:
            return
        cats = self._draft["cat"]
        if text.strip() == "":
            cats[key] = None
            self._mark_draft()
            return
        colour = _hex(text.strip())
        if colour is None:
            self._notice = "Use a colour like #1a1c20."
            self._publish()
            return
        cats[key] = colour
        self._mark_draft()

    @Slot(str)
    def resetGroup(self, name: str) -> None:
        keys = _GROUPS.get(name)
        if keys is None:
            return
        fresh = advanced_default()
        for key in keys:
            self._draft[key] = copy.deepcopy(fresh[key])
        self._mark_draft()

    @Slot()
    def resetAdvanced(self) -> None:
        self._draft = advanced_default()
        self._mark_draft()

    @Slot()
    def done(self) -> None:
        self._choice = dict(self._draft_choice)
        self._advanced = copy.deepcopy(self._draft)
        self._dirty = False
        self._page = "sections"
        self._prompt = ""
        self._commit()

    @Slot()
    def exportLook(self) -> None:
        self._export_text = export_document(self._draft_choice, self._draft)
        self._publish()

    @Slot()
    def beginExport(self) -> None:
        self._export_text = export_document(self._draft_choice, self._draft)
        self._prompt = "export"
        self._publish()

    @Slot(str)
    def importText(self, text: str) -> None:
        parsed, error = import_document(text)
        if parsed is None:
            self._import_error = error
            self._prompt = "import"
            self._publish()
            return
        self._draft_choice = dict(parsed["choice"])
        self._draft = copy.deepcopy(parsed["advanced"])
        self._import_error = ""
        self._notice = "Imported. Choose Done to apply the look."
        self._mark_draft()

    @Slot(str)
    def saveAs(self, name: str) -> None:
        clean = name.strip()
        if not clean:
            self._save_error = "Name the look first."
            self._prompt = "save"
            self._publish()
            return
        self._saved = [
            *self._saved,
            {
                "name": clean,
                "preset": self._draft_choice["preset"],
                "mode": self._draft_choice["mode"],
                "contrast": self._draft_choice["contrast"],
                "density": self._draft_choice["density"],
                "advanced": copy.deepcopy(self._draft),
            },
        ]
        self._save_error = ""
        self._notice = "Saved."
        self._commit()

    @Slot(str)
    def useSaved(self, name: str) -> None:
        """Wear a look kept with Save as new. Applies at once, like the basic dials."""
        for item in self._saved:
            if item["name"] != name:
                continue
            scale = self._advanced.get("scale")
            self._choice = {key: item[key] for key in ("preset", "mode", "contrast", "density")}
            self._advanced = copy.deepcopy(item["advanced"])
            if scale is not None:
                self._advanced["scale"] = scale
            self._draft_choice = dict(self._choice)
            self._draft = copy.deepcopy(self._advanced)
            self._dirty = False
            self._notice = f"Applied {name}."
            self._commit()
            return

    @Slot(str)
    def forgetSaved(self, name: str) -> None:
        kept = [item for item in self._saved if item["name"] != name]
        if len(kept) == len(self._saved):
            return
        self._saved = kept
        self._notice = "Deleted."
        self._commit()

    @Slot()
    def beginImport(self) -> None:
        self._prompt = "import"
        self._import_error = ""
        self._publish()

    @Slot()
    def beginSave(self) -> None:
        self._prompt = "save"
        self._save_error = ""
        self._publish()

    @Slot()
    def dismissPrompt(self) -> None:
        self._prompt = ""
        self._publish()

    @Slot(str)
    def confirmPrompt(self, text: str) -> None:
        kind = self._prompt
        self._prompt = ""
        if kind == "import":
            self.importText(text)
        elif kind == "save":
            self.saveAs(text)
        else:
            self._publish()

    @Slot(str)
    def setPreviewFit(self, mode: str) -> None:
        if mode in ("Fit", "Actual"):
            self._preview_fit = mode
            self._publish()

    @Slot(str)
    def setPreviewView(self, name: str) -> None:
        if name in ("week", "day", "month"):
            self._preview_view = name
            if name == "month" and hasattr(self, "_preview"):
                month_bridge = getattr(self._preview, "_passive_month", None)
                if month_bridge is not None and hasattr(month_bridge, "activate_preview"):
                    month_bridge.activate_preview()
            self._publish()

    @Slot(str)
    def fixRole(self, role: str) -> None:
        mode = mode_of(self._draft_choice, self._worn_dark())
        for item in reading_problems(mode, self._draft):
            if item["role"] != role:
                continue
            if role == "now":
                self._draft["now"] = item["fixed"]
            elif role in CATEGORY_KEYS:
                self._draft["cat"][role] = item["fixed"]
            self._mark_draft()
            return

    @Slot()
    def fixAll(self) -> None:
        mode = mode_of(self._draft_choice, self._worn_dark())
        for item in reading_problems(mode, self._draft):
            role = item["role"]
            if role == "now":
                self._draft["now"] = item["fixed"]
            elif role in CATEGORY_KEYS:
                self._draft["cat"][role] = item["fixed"]
        self._mark_draft()

    def _in_pairing_view(self) -> bool:
        return (
            self._bridge.screen == "settings"  # type: ignore[attr-defined]
            and self._section == "sync"
            and self._page == "sections"
        )

    @Slot()
    def pair(self) -> None:
        # One start in flight at a time: a second activation while the first offer is
        # still pending is ignored, so the older callback cannot replace a newer offer.
        if self._pair_starting:
            return
        session = self._window.session
        self._pair_gen += 1
        gen = self._pair_gen
        self._pair_starting = True
        self._publish()

        def finish(offer: Any, error: Exception | None) -> None:
            def apply() -> None:
                # Only this start's own answer frees the guard: a stale answer after a dismiss and a
                # new Pair must leave the newer pending start in place.
                if gen != self._pair_gen:
                    return
                self._pair_starting = False
                if not self._in_pairing_view():
                    self._publish()
                    return
                if error is not None or not isinstance(offer, dict):
                    self._pair_code = ""
                    self._pair_status = ""
                    self._pair_seconds = 0
                    self._pair_tries = 0
                    self._pair_open = False
                    self._pair_error = str(error) if error is not None else "Pairing did not start."
                else:
                    self._pair_code = str(offer.get("display_code") or "")
                    self._pair_error = ""
                    self._pair_open = bool(self._pair_code)
                    self._pair_copied = False
                    self._pair_watch.start()
                    self._pair_tick()
                    return
                self._publish()

            # Owned by this bridge: a bridge dropped before the turn ends takes the timer with it.
            QTimer.singleShot(0, self, apply)

        def expire() -> None:
            # The start never answered: invalidate it so a late answer drops as stale,
            # and free Copy and Start a new code instead of wedging them until restart.
            if gen != self._pair_gen or not self._pair_starting:
                return
            self._pair_gen += 1
            self._pair_starting = False
            # A code still on screen is no longer the one the computer offers once a newer start was
            # asked for, so close the pop-up and drop it, as a lost service does; the row says why.
            self._pair_watch.stop()
            self._pair_code = ""
            self._pair_status = ""
            self._pair_seconds = 0
            self._pair_tries = 0
            self._pair_open = False
            self._pair_error = "Pairing did not start."
            self._publish()

        QTimer.singleShot(PAIR_START_TIMEOUT_MS, self, expire)
        try:
            started = session.begin_pairing(finish)
        except Exception as exc:
            self._pair_gen += 1
            self._pair_starting = False
            self._pair_code = ""
            self._pair_status = ""
            self._pair_seconds = 0
            self._pair_tries = 0
            self._pair_open = False
            self._pair_error = str(exc) or "Pairing did not start."
            self._publish()
            return
        if not started:
            self._pair_starting = False
            self._pair_code = ""
            self._pair_status = ""
            self._pair_seconds = 0
            self._pair_tries = 0
            self._pair_open = False
            self._pair_error = "Sign in on this computer before pairing a phone."
            self._publish()

    @Slot()
    def copyPairCode(self) -> None:
        if not self._pair_code:
            return
        clipboard = QGuiApplication.clipboard()
        if clipboard is not None:
            clipboard.setText(self._pair_code)
        self._pair_copied = True
        self._pair_copy_reset.start()
        self._publish()

    @Slot()
    def closePairing(self) -> None:
        """Dismissing the pop-up stops the watch and clears the published code and countdown,
        so the Settings row cannot show a frozen code."""
        self._pair_gen += 1
        # A start left pending belongs to the older gen: drop the guard so a new Pair
        # works, while the late answer is still ignored as stale.
        was_starting = self._pair_starting
        self._pair_starting = False
        changed = self._pair_open or bool(self._pair_code) or bool(self._pair_status) or was_starting
        self._pair_open = False
        self._pair_code = ""
        self._pair_status = ""
        self._pair_seconds = 0
        self._pair_tries = 0
        self._pair_copied = False
        if self._pair_watch.isActive():
            self._pair_watch.stop()
        if changed:
            self._publish()

    def _pair_tick(self) -> None:
        """The open code's words: its countdown and tries while it waits, else close and clear."""
        status = self._window.session.pairing_status()
        state = status.get("state") if isinstance(status, dict) else None
        if state == "waiting":
            left = max(0, (int(status["expires_at_ms"]) - wall_clock.now_ms()) // 1000)
            self._pair_seconds = left
            self._pair_tries = int(status["tries_left"])
            tries = tries_words(self._pair_tries)
            self._pair_status = f"{countdown_words(left)}. {tries}. {PAIR_ONCE}"
        else:
            self._pair_watch.stop()
            self._pair_status = ""
            self._pair_seconds = 0
            self._pair_tries = 0
            self._pair_copied = False
            self._pair_code = ""
            self._pair_open = False
            if state != "paired":
                self._pair_error = (pair_problem(state) if state is not None else "") or PAIR_CLOSED
        self._publish()

    @Slot()
    def openAccount(self) -> None:
        self._window._open_account()

    @Slot()
    def signOut(self) -> None:
        session = getattr(self._window, "session", None)
        if session is not None and session.busy:
            return
        self._window._log_out()

    @Slot()
    def runSetup(self) -> None:
        self._window._run_setup_again()

    @Slot(bool)
    def setDeveloperBuilds(self, on: bool) -> None:
        self._window._updates["developer_builds"] = bool(on)
        self._window._save_look()
        self._publish()

    @Slot()
    def checkUpdates(self) -> None:
        self._window._check_updates(asked=True)

    @Slot()
    def reportProblem(self) -> None:
        feedback.open_form()
