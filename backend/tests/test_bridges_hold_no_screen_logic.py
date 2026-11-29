"""Screen helpers hold no decision the engine does not already own.

The same scan as test_wrappers_hold_no_engine_logic.py flags a function, plus three things a
screen helper hides decisions behind: an f-string or format call that builds a sentence, an `if` on
anything but `is None`, and a `match`. A locked file is checked whole: every flagged function is
named with why it stays. A partial file names the functions this slice moved, and only those are
checked.
"""

from __future__ import annotations

import ast
from pathlib import Path

from backend.tests.test_wrappers_hold_no_engine_logic import functions_of, is_none_check, is_stays

ROOT = Path(__file__).resolve().parents[2]

# Whole files. A method stays only when the scanner still flags Qt marshalling it cannot give up.
LOCKED: dict[str, dict[str, str]] = {
    "desktop/native/hours/geometry.py": {},
    "desktop/native/hours/month_cells.py": {},
    "desktop/native/hours/scale.py": {},
    "desktop/native/hours/words.py": {},
    "desktop/native/motion_level.py": {},
    "desktop/native/look.py": {"_cached_look_json": "keeps the engine's look JSON answers in an LRU cache"},
    "desktop/native/sheet_rules.py": {},
    "desktop/native/settings_copy.py": {
        "_seen_weekday": "reads the computer's local weekday name for the engine"
    },
    "desktop/native/account_copy.py": {},
    "desktop/native/material/bridge_month.py": {
        "MonthBridge._note": "emits this bridge's and its parent shell's Qt changed signals",
        "MonthBridge._publish": "updates Qt list models only when rows changed and emits Qt signals",
    },
    "desktop/native/material/bridge_week.py": {
        "_steady_ms": "reads the monotonic clock in milliseconds for the engine",
        "_moment": "reads the session wall clock as local datetime for the engine",
        "WeekBridge._connect_session": "connects Qt signals on the session to this bridge's slots",
        "WeekBridge._publish": "updates Qt list models only when rows changed and emits Qt signals",
    },
    "desktop/native/material/bridge_focus.py": {
        "FocusBridge.show": "reads Qt's active focus item and the window's page, then emits Qt signals",
        "FocusBridge.hide": "emits Qt signals and hands the focus restore to a QTimer on the Qt loop",
    },
    "desktop/native/material/sheet_homework.py": {
        "HomeworkDraft._stamp": "reads the session wall clock as a local date and minute for the engine",
    },
    "desktop/native/material/theme.py": {
        "tokens_path": "reads the computer's font and theme locations for the engine",
        "qml_path": "locates the QML files the Qt shell loads",
        "_schemes": "keeps the engine's theme answers in a cache",
        "register_fonts": "registers the bundled fonts with Qt",
        "store_material": "writes the look file with Python's JSON spelling",
    },
    "desktop/native/layout_choice.py": {},
    "desktop/native/material/bridge_alarms.py": {},
    "desktop/native/material/bridge_hours.py": {},
    "desktop/native/material/bridge_info.py": {},
    "desktop/native/material/bridge_manage.py": {
        "AccountActions.import_account": "opens the system file picker and reads the chosen backup file from disk",
        "AccountActions.import_file": "opens the system file picker and reads the chosen week or day file from disk",
    },
    "desktop/native/material/day_board.py": {},
    "desktop/native/material/bridge_day.py": {
        "_moment": "reads the session wall clock as local datetime for the engine",
        "DayBridge._connect_session": "connects Qt signals on the session to this bridge's slots",
        "DayBridge._publish": "updates Qt list models only when rows changed and emits Qt signals",
    },
    "desktop/native/material/bridge_myday.py": {},
    "desktop/native/material/sheet_block.py": {},
    "desktop/native/material/sheet_preview.py": {},
}

# What the sheets bridge's first half moved to the engine: its lifecycle, saves, deletes, alarms and
# the notice bar. The Late, Unfinished, Routines, More, Update and Manage sheets still hold theirs.
SHEETS_BRIDGE_MOVED = (
    "__init__",
    "_alarms_now",
    "_announce",
    "_answer_edited",
    "_answer_save",
    "_ask_block_delete",
    "_ask_block_save",
    "_ask_delete_draft",
    "_cancel_drag",
    "_check_one_off",
    "_close",
    "_delete_alarm",
    "_delete_block",
    "_delete_homework",
    "_dismiss_ask",
    "_draft",
    "_drop_kept",
    "_edit_block_draft",
    "_form_about",
    "_form_account",
    "_form_alarm",
    "_form_block",
    "_form_help",
    "_form_homework",
    "_form_late",
    "_form_none",
    "_form_preview",
    "_form_restore",
    "_form_routines",
    "_form_unfinished",
    "_form_update",
    "_form_week_list",
    "_hold_for_save",
    "_keep_block",
    "_keep_homework",
    "_live_days_ticked_back",
    "_new_event_values",
    "_no_entries",
    "_on_busy",
    "_on_save_answered",
    "_on_saved",
    "_open",
    "_open_alarm_sheet",
    "_plan",
    "_preview_edit",
    "_publish",
    "_run",
    "_run_handler",
    "_save_block",
    "_save_homework",
    "_save_repeat",
    "_save_week_copy",
    "_say",
    "_session",
    "_set",
    "_show_doubled",
    "_sign_out_no",
    "_sign_out_yes",
    "_spread_after_save",
    "_step",
    "_stopped_one_off",
    "_take_spread_plan",
    "_wait_for_write",
    "_write_alarms",
    "active",
    "addCheck",
    "addLink",
    "answer",
    "ask",
    "askDeleteBlock",
    "back",
    "canSave",
    "closeSheet",
    "dismissNotice",
    "editBlock",
    "editHomework",
    "escapeSheet",
    "forceClose",
    "form",
    "goto",
    "kind",
    "moreEntries",
    "moreOpen",
    "next",
    "notice",
    "noticeUndo",
    "openAlarm",
    "openBlock",
    "openBlockAt",
    "openHomework",
    "openHomeworkAt",
    "open_preview",
    "pauseNotice",
    "pose_edited",
    "previewCheck",
    "previewDay",
    "previewLength",
    "previewStart",
    "refresh",
    "remove",
    "removeAlarm",
    "removeCheck",
    "removeLink",
    "resumeNotice",
    "save",
    "saveAlarm",
    "savePreview",
    "setAlarmEnabled",
    "setAlarmNumber",
    "setAlarmText",
    "setDragRangeActive",
    "setFlag",
    "setNumber",
    "setText",
    "toggleAlarmDay",
    "toggleCheck",
    "toggleDay",
    "undoNotice",
    "unpin",
)

# Settings Part A (P5-E1): hours editors, preferences, timers, alerts and computer setters.
# Look drafts, PassiveMonthBridge, Phone/sync and playTone's Bell/SpotifyPlayer (P6) stay for E2/P6.
SETTINGS_BRIDGE_MOVED = (
    "_unsaved",
    "_write_seq",
    "_failed_at",
    "_timer_custom",
    "_timer_note",
    "_spotify_error",
    "_reminder_limits",
    "_apply_write_finish",
    "_after_write_dispatch",
    "_apply_font",
    "_apply_pref",
    "_write",
    "setClock",
    "setFocusAudio",
    "setSpotify",
    "setReminder",
    "setReminderLead",
    "_round_to_grid",
    "setTimerPreset",
    "setTimerLength",
    "setAutoSplit",
    "setAutoComplete",
    "setAutoMute",
    "setReminderSound",
    "setTone",
    "openAlarm",
    "setDnd",
    "setVolume",
    "setEndChime",
    "setTray",
    "setAccent",
    "setAccentChips",
    "setFont",
    "_school_block",
    "_this_week",
    "_redraw_study",
    "addWorkPreset",
    "addWorkCustom",
    "removeWorkWindow",
    "toggleWorkDay",
    "setWorkStart",
    "setWorkEnd",
    "setWorkSubject",
    "addProtected",
    "removeProtected",
    "toggleProtectedDay",
    "setProtectedStart",
    "setProtectedEnd",
    "setProtectedTitle",
    "setProtectedKind",
    "_run_study_save",
    "saveStudyHours",
    "discardStudyHours",
    "toggleSchoolDay",
    "setSchoolStart",
    "setSchoolEnd",
    "discardSchoolHours",
    "_fail_school_save",
    "_clean_school_save",
    "_finish_school_delete",
    "_delete_school_hours",
    "_apply_school_save",
    "saveSchoolHours",
    "setSplit",
    "setCutoff",
    "setBuffer",
    "setWeekStart",
    "_on_week_start",
    "setDragStep",
    "setUrgent",
    "setWeekendFree",
    "setShowWeekends",
    "setStartAtLogin",
    "setAnimations",
    "setOpenOn",
    "setPlanningStyle",
    "setShortcuts",
    "setLetterKeys",
)

# Files that still hold other decisions. Only these functions moved.
PARTIAL: dict[str, set[str]] = {
    "desktop/native/fields.py": {"week_starts_on", "week_start_day", "read_clock"},
    "desktop/native/material/bridge_settings.py": {
        "_noop",
        "_caps_json",
        "_reminder_state",
        "_timer_state",
        *(f"SettingsBridge.{name}" for name in SETTINGS_BRIDGE_MOVED),
    },
    "desktop/native/material/bridge_sheets.py": {
        "_dirty",
        "_invoke",
        "_never",
        "_nothing",
        "_title_of",
        "doubled_words",
        *(f"SheetsBridge.{name}" for name in SHEETS_BRIDGE_MOVED),
    },
    "desktop/native/weekmodel.py": {"homework_time_sentence", "end_after_start_words"},
    "desktop/native/widgets.py": {"overdue_unfinished"},
    "desktop/native/material/bridge_account.py": {
        "AccountBridge.__init__",
        "AccountBridge._kept_token",
        "AccountBridge._phase",
        "AccountBridge.codes",
        "AccountBridge.show_sign_in",
        "AccountBridge.showSignIn",
        "AccountBridge.showCreate",
        "AccountBridge.showReset",
        "AccountBridge.setUsername",
        "AccountBridge.setPassword",
        "AccountBridge.setRecoveryCode",
        "AccountBridge.setNewPassword",
        "AccountBridge.setKeepSignedIn",
        "AccountBridge._run_auth",
        "AccountBridge.submit",
        "AccountBridge.explainWhy",
        "AccountBridge.dismissWhy",
        "AccountBridge.show_recovery",
        "AccountBridge.setRecoveryAck",
        # copyCodes (QApplication.clipboard) and _write_codes (recovery file write) keep their OS/Qt
        # plumbing here for P6/P7; both hold no decision logic once Rust builds the payload and labels.
        "AccountBridge.copyCodes",
        "AccountBridge.saveCodes",
        "AccountBridge._write_codes",
        "AccountBridge.finishRecovery",
        "AccountBridge.show_app",
        "AccountBridge.pose_edited",
        "AccountBridge.ask",
        "AccountBridge.pose_question",
        "AccountBridge._run_prompt",
        "AccountBridge._run_question_choice",
        "AccountBridge._clear_question",
        "AccountBridge._run_edited_done",
        "AccountBridge.answer",
        "AccountBridge.closeSheet",
        "AccountBridge._finish_edited",
        "AccountBridge.phase",
        "AccountBridge.heading",
        "AccountBridge.note",
        "AccountBridge.username",
        "AccountBridge.password",
        "AccountBridge.keepSignedIn",
        "AccountBridge.usernameHint",
        "AccountBridge.passwordHint",
        "AccountBridge.usernameProblem",
        "AccountBridge.passwordProblem",
        "AccountBridge.recoveryProblem",
        "AccountBridge.newPasswordProblem",
        "AccountBridge.statusLine",
        "AccountBridge.busy",
        "AccountBridge.whyVisible",
        "AccountBridge.whyOpen",
        "AccountBridge.whyLink",
        "AccountBridge.whyTitle",
        "AccountBridge.whyBody",
        "AccountBridge.recoveryCode",
        "AccountBridge.newPassword",
        "AccountBridge.recoveryCodes",
        "AccountBridge.recoveryAck",
        "AccountBridge.recoveryReady",
        "AccountBridge.copyLabel",
        "AccountBridge.saveLabel",
        "AccountBridge.recoveryStatus",
        "AccountBridge.recoveryAckLabel",
        "AccountBridge.recoveryContinueLabel",
        "AccountBridge.recoveryWait",
        "AccountBridge.recoveryKeep",
        "AccountBridge._on_busy",
        "AccountBridge._on_resume_failed",
        "AccountBridge._on_status",
        "AccountBridge._field_for",
        "AccountBridge._show_problem",
        "AccountBridge._clear_problems",
        "AccountBridge._recovery_problem",
        "AccountBridge._reset_recovery_labels",
    },
}


def _defined(tree: ast.AST) -> set[str]:
    found: set[str] = set()

    def scan(body: list[ast.stmt], prefix: str) -> None:
        for node in body:
            if isinstance(node, ast.ClassDef):
                scan(node.body, f"{prefix}{node.name}.")
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                found.add(f"{prefix}{node.name}")

    if isinstance(tree, ast.Module):
        scan(tree.body, "")
    return found


def _formats(node: ast.Call) -> bool:
    if not node.args and not node.keywords:
        return False
    func = node.func
    return (isinstance(func, ast.Attribute) and func.attr in {"format", "format_map"}) or (
        isinstance(func, ast.Name) and func.id == "format"
    )


def _choice(test: ast.expr) -> bool:
    """An `if` that decides: anything but `x is None` / `x is not None`."""
    return not (isinstance(test, ast.Compare) and is_none_check(test))


def _screen_hits(node: ast.AST, qual: str, stays: set[str]) -> list[str]:
    found: list[str] = []

    def walk(item: ast.AST, here: str) -> None:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            nested = f"{here}.{item.name}"
            if not is_stays(stays, nested):
                found.extend(_screen_hits(item, nested, stays))
            return
        if isinstance(item, ast.Lambda):
            walk(item.body, here)
            return
        built = isinstance(item, ast.JoinedStr) and any(
            isinstance(value, ast.FormattedValue) for value in item.values
        )
        if built or (isinstance(item, ast.Call) and _formats(item)):
            found.append(f"{here}: an f-string or format builds a sentence")
        elif isinstance(item, (ast.If, ast.IfExp, ast.While)) and _choice(item.test):
            found.append(f"{here}: an if decides")
        elif isinstance(item, ast.Match):
            found.append(f"{here}: a match decides")
        for child in ast.iter_child_nodes(item):
            walk(child, here)

    body = node.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else [node]
    for stmt in body:
        walk(stmt, qual)
    return found


def _problems(tree: ast.AST, stays: set[str]) -> list[str]:
    """Every decision outside `stays`: the wrappers' scan, then the screen helpers' own checks."""
    problems = functions_of(tree, stays)

    def scan(body: list[ast.stmt], prefix: str) -> None:
        for node in body:
            if isinstance(node, ast.ClassDef):
                scan(node.body, f"{prefix}{node.name}.")
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                qual = f"{prefix}{node.name}"
                if not is_stays(stays, qual):
                    problems.extend(_screen_hits(node, qual, stays))

    if isinstance(tree, ast.Module):
        scan(tree.body, "")
    return sorted(set(problems))


def _flagged(tree: ast.AST) -> set[str]:
    return {problem.split(":", 1)[0] for problem in _problems(tree, set())}


def _parse(path: str) -> ast.AST:
    file = ROOT / path
    return ast.parse(file.read_text(encoding="utf-8"), filename=str(file))


def test_locked_bridges_hold_no_screen_logic() -> None:
    for path, stays in LOCKED.items():
        tree = _parse(path)
        defined = _defined(tree)
        missing = sorted(name for name in stays if name not in defined)
        assert not missing, f"{path} names nothing:\n" + "\n".join(missing)
        covered = [
            name for name in stays if any(name.startswith(f"{other}.") for other in stays if other != name)
        ]
        assert not covered, f"{path} a shorter prefix already covers:\n" + "\n".join(covered)
        flagged = _flagged(tree)
        unused = sorted(
            name for name in stays if not any(item == name or item.startswith(f"{name}.") for item in flagged)
        )
        assert not unused, f"{path} nothing flagged needs these:\n" + "\n".join(unused)
        blank = sorted(name for name, why in stays.items() if not why.strip())
        assert not blank, f"{path} say why these stay:\n" + "\n".join(blank)
        problems = _problems(tree, set(stays))
        assert not problems, f"{path}\n" + "\n".join(problems)


def test_partial_bridges_hold_no_screen_logic() -> None:
    for path, names in PARTIAL.items():
        tree = _parse(path)
        defined = _defined(tree)
        missing = sorted(names - defined)
        assert not missing, f"{path} no longer defines:\n" + "\n".join(missing)
        problems = _problems(tree, defined - names)
        assert not problems, f"{path}\n" + "\n".join(problems)
