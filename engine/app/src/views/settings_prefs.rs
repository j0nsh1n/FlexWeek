//! Settings Part A view-model: Study hours & School hours editors, preference capability
//! resolution, reminder/timer projections, optimistic preference write state machine, preference
//! setter validation, School hours repeat save/delete planning, and test-tone sound selection
//! (2.0.0 plan, slice P5-E1).
//!
//! Pure over serde_json values: nothing here reads a clock, draws a random id, or talks to OS
//! audio or files.

use std::collections::BTreeSet;

use flexweek_engine::desk::calendar::{DAY_FULL, DAYS, SETUP_SCHOOL_ID};
use flexweek_engine::desk::remind::{REMINDER_LEAD_DEFAULT_MIN, reminder_lead_min};
use flexweek_engine::desk::reuse::AVAILABILITY_LIMIT;
use flexweek_engine::desk::weekmodel::hhmm_text;
use flexweek_engine::model::valid_spotify_url;
use flexweek_engine::plan::{snap_minutes, timer_presets};
use flexweek_engine::shown::this_week_line_on_shown_week;
use flexweek_engine::stored::{py_str, truthy, type_name};
use flexweek_engine::time::{SLOT_MIN, hhmm_to_minutes, minutes_to_hhmm, py_int};
use flexweek_engine::{EngineError, EngineResult, ErrorKind};
use flexweek_service::preferences::FIELDS as PREFERENCE_FIELDS;
use serde_json::{Map, Value, json};

use crate::session::preferences::WORK_WINDOW_PRESETS;
use crate::session::sheet_check::block_sheet_problem;
use crate::views::copy::{
    ALARM_NOTE, ALARM_TONE_LABELS, BLOCK_SONG_NOTE, DND_NOTE, FOCUS_AUDIO_NOTE, NO_PROTECTED,
    NO_SCHOOL_DAYS, NO_SOUND, NO_STUDY_HOURS, PLANNING_STYLES, PROTECTED_WORDS, SCHOOL_HOURS_NOTE,
    SPLIT_ROUNDED, SPOTIFY_LINK_HINT, SPOTIFY_TONE_REST, STUDY_HOURS_LINE, TRAY_NOTE,
};
use crate::views::hours::{DRAG_STEPS, WEEK_STARTS, drag_step, end_after_start_words, read_clock};
use crate::views::manage_info_alarms::{FALLBACK_SOUND, MAX_ALARMS, SOUNDS, alarm_rows};
use crate::views::theme::{ACCENTS, FONTS};

pub const PROTECTED_KINDS: [&str; 3] = ["downtime", "commute", "meal"];
pub const CUTOFFS: [&str; 7] = [
    "20:00", "20:30", "21:00", "21:30", "22:00", "22:30", "23:00",
];
pub const REMINDERS: [&str; 4] = ["off", "5", "10", "15"];
pub const LEAD_MAX: i64 = 120;
pub const AUDIO: [(&str, &str); 5] = [
    ("Off", "off"),
    ("Rain", "rain"),
    ("Lo-Fi", "lo-fi"),
    ("White noise", "white-noise"),
    ("Spotify", "spotify"),
];
pub const OPEN_ON: [(&str, &str); 4] = [
    ("Week", "week"),
    ("Day", "day"),
    ("Month", "month"),
    ("My day", "myday"),
];
pub const ANIMATIONS: [(&str, &str); 4] = [
    ("Off", "off"),
    ("Reduce", "reduce"),
    ("Normal", "normal"),
    ("More", "extra"),
];
pub const SAVE_REFUSED: &str = "Couldn't save that change. Try again.";
pub const SPOTIFY_LINK_ERROR: &str = "Use a link that starts with https://open.spotify.com.";
pub const STUDY_TIME_ERROR: &str = "Type a time such as 4 pm or 16:00.";
pub const SCHOOL_TIME_ERROR: &str = "Type a time such as 8 am or 08:00.";
pub const NO_DAY_ERROR: &str = "Pick at least one day.";
pub const SCHOOL_DELETED_NOTICE: &str = "Deleted School from this week and every week after.";
pub const SCHOOL_DELETE_LABEL: &str = "deleting School";
pub const SCHOOL_EDIT_LABEL: &str = "editing School hours";

const WEEKEND_FREE_CANDIDATES: [&str; 4] = [
    "weekend_homework_free",
    "weekends_homework_free",
    "keep_weekends_free",
    "weekend_free",
];
const BUFFER_CANDIDATES: [&str; 2] = ["buffer_min", "smart_buffer_min"];
const URGENT_CANDIDATES: [&str; 2] = ["urgent_first", "prioritize_urgent"];

const TIMER_LENGTHS: [(&str, &str, i64, i64, i64); 4] = [
    ("work", "timer_work_min", 1, 180, 30),
    ("break", "timer_break_min", 1, 60, 15),
    ("long", "timer_long_break_min", 1, 120, 30),
    ("every", "timer_long_break_every", 2, 12, 4),
];

fn type_error(message: impl Into<String>) -> EngineError {
    EngineError {
        kind: ErrorKind::Type,
        message: message.into(),
    }
}

fn py_title(text: &str) -> String {
    let mut out = String::with_capacity(text.len());
    let mut prev_cased = false;
    for ch in text.chars() {
        if ch.is_alphabetic() {
            if prev_cased {
                for lower in ch.to_lowercase() {
                    out.push(lower);
                }
            } else {
                for upper in ch.to_uppercase() {
                    out.push(upper);
                }
            }
            prev_cased = true;
        } else {
            out.push(ch);
            prev_cased = false;
        }
    }
    out
}

fn has_field(fields: &[&str], name: &str) -> bool {
    fields.contains(&name)
}

fn parse_py_int(value: &Value) -> Option<i64> {
    match value {
        Value::Bool(flag) => Some(i64::from(*flag)),
        Value::Number(num) => num
            .as_i64()
            .or_else(|| num.as_f64().map(|float| float.trunc() as i64)),
        Value::String(text) => py_int(text).ok(),
        _ => None,
    }
}

fn truthy_int(value: Option<&Value>, default: i64) -> i64 {
    match value {
        Some(val) if truthy(Some(val)) => parse_py_int(val).unwrap_or(default),
        _ => default,
    }
}

fn clock_minutes(clock: &str) -> EngineResult<i64> {
    if clock == "24:00" {
        Ok(1440)
    } else {
        hhmm_to_minutes(clock)
    }
}

fn toggle_days(days: &[i64], day: i64) -> Vec<i64> {
    let mut set: BTreeSet<i64> = days.iter().copied().collect();
    if !set.remove(&day) {
        set.insert(day);
    }
    set.into_iter().collect()
}

fn sorted_days_from_value(value: Option<&Value>) -> EngineResult<Vec<i64>> {
    let Some(val) = value else {
        return Ok(Vec::new());
    };
    if val.is_null() {
        return Ok(Vec::new());
    }
    let Value::Array(items) = val else {
        return Err(type_error(format!(
            "days must be a list, got {}",
            type_name(val)
        )));
    };
    let mut out = Vec::with_capacity(items.len());
    for item in items {
        let Some(day) = parse_py_int(item) else {
            return Err(type_error(format!(
                "day must be an int, got {}",
                type_name(item)
            )));
        };
        out.push(day);
    }
    out.sort_unstable();
    Ok(out)
}

fn required_string<'a>(map: &'a Map<String, Value>, key: &str) -> EngineResult<&'a str> {
    let Some(value) = map.get(key) else {
        return Err(EngineError::key(key));
    };
    value
        .as_str()
        .ok_or_else(|| type_error(format!("{key} must be a string, got {}", type_name(value))))
}

fn optional_text(map: &Map<String, Value>, key: &str) -> String {
    match map.get(key) {
        Some(value) if truthy(Some(value)) => py_str(value),
        _ => String::new(),
    }
}

fn protected_label(kind: &str) -> &str {
    PROTECTED_WORDS
        .iter()
        .find_map(|(k, label)| (*k == kind).then_some(*label))
        .unwrap_or(kind)
}

fn tone_label(name: &str) -> String {
    ALARM_TONE_LABELS
        .iter()
        .find_map(|(k, label)| (*k == name).then_some((*label).to_string()))
        .unwrap_or_else(|| py_title(name))
}

fn formatted_split_rounded() -> String {
    SPLIT_ROUNDED.replace("{step}", "15")
}

/// Capability-resolved planner preference names.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Capabilities {
    pub weekend_free: Option<String>,
    pub buffer: Option<String>,
    pub urgent: Option<String>,
    pub split: Option<String>,
    pub show_weekends: Option<String>,
}

impl Capabilities {
    pub fn resolve(fields: &[&str]) -> Self {
        let pick = |candidates: &[&str]| {
            candidates
                .iter()
                .find(|name| has_field(fields, name))
                .map(|name| (*name).to_string())
        };
        Self {
            weekend_free: pick(&WEEKEND_FREE_CANDIDATES),
            buffer: pick(&BUFFER_CANDIDATES),
            urgent: pick(&URGENT_CANDIDATES),
            split: has_field(fields, "split_long_tasks").then(|| "split_long_tasks".to_string()),
            show_weekends: has_field(fields, "show_weekends").then(|| "show_weekends".to_string()),
        }
    }

    pub fn from_default_fields() -> Self {
        Self::resolve(PREFERENCE_FIELDS)
    }

    pub fn from_json(value: &Value) -> EngineResult<Self> {
        let Value::Object(map) = value else {
            return Err(type_error(format!(
                "capabilities must be a dict, got {}",
                type_name(value)
            )));
        };
        let opt_str = |key: &str| -> EngineResult<Option<String>> {
            match map.get(key) {
                None | Some(Value::Null) => Ok(None),
                Some(Value::String(text)) => Ok(Some(text.clone())),
                Some(other) => Err(type_error(format!(
                    "capabilities.{key} must be str or None, got {}",
                    type_name(other)
                ))),
            }
        };
        Ok(Self {
            weekend_free: opt_str("weekend_free")?,
            buffer: opt_str("buffer")?,
            urgent: opt_str("urgent")?,
            split: opt_str("split")?,
            show_weekends: opt_str("show_weekends")?,
        })
    }

    pub fn to_json(&self) -> Value {
        json!({
            "weekend_free": self.weekend_free,
            "buffer": self.buffer,
            "urgent": self.urgent,
            "split": self.split,
            "show_weekends": self.show_weekends,
        })
    }
}

/// Option tables exported once from Rust so Python does not keep copies.
pub fn static_tables_json() -> Value {
    let tones: Vec<Value> = SOUNDS
        .iter()
        .map(|name| json!({"label": tone_label(name), "value": name}))
        .collect();
    let mut timer_choices: Vec<Value> = timer_presets()
        .iter()
        .map(|item| {
            json!({
                "label": item.get("label").and_then(Value::as_str).unwrap_or(""),
                "value": item.get("id").and_then(Value::as_str).unwrap_or(""),
            })
        })
        .collect();
    timer_choices.push(json!({"label": "Custom", "value": "custom"}));
    let audio: Vec<Value> = AUDIO
        .iter()
        .map(|(label, value)| json!([label, value]))
        .collect();
    let open_on: Vec<Value> = OPEN_ON
        .iter()
        .map(|(label, value)| json!({"label": label, "value": value}))
        .collect();
    let animations: Vec<Value> = ANIMATIONS
        .iter()
        .map(|(label, value)| json!({"label": label, "value": value}))
        .collect();
    let reminder_chips: Vec<Value> = vec![
        json!({"label": "Off", "value": "off"}),
        json!({"label": "5m", "value": "5"}),
        json!({"label": "10m", "value": "10"}),
        json!({"label": "15m", "value": "15"}),
    ];
    json!({
        "cutoffs": CUTOFFS,
        "reminders": REMINDERS,
        "leadMax": LEAD_MAX,
        "reminderChips": reminder_chips,
        "audio": audio,
        "tones": tones,
        "timerChoices": timer_choices,
        "saveRefused": SAVE_REFUSED,
        "openOn": open_on,
        "animations": animations,
    })
}

/// HH:MM on the 15-minute grid for a time the student typed, or None when it is not a time.
/// An end of the day is `"24:00"`.
pub fn grid_clock(text: &str, end: bool) -> Option<String> {
    let minute = read_clock(text, end, false)?;
    if minute >= 1440 {
        return Some("24:00".to_string());
    }
    Some(minutes_to_hhmm(minute - minute % SLOT_MIN))
}

pub fn new_window_json() -> Value {
    json!({"days": [0, 1, 2, 3, 4], "start": "16:00", "end": "18:00"})
}

pub fn new_protected_json() -> Value {
    json!({
        "days": [0, 1, 2, 3, 4],
        "kind": "downtime",
        "start": "17:00",
        "end": "18:00",
        "title": "",
    })
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct StudyWindow {
    pub days: Vec<i64>,
    pub start: String,
    pub end: String,
    pub subject: String,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ProtectedRow {
    pub days: Vec<i64>,
    pub kind: String,
    pub start: String,
    pub end: String,
    pub title: String,
}

/// Study windows and protected times being edited in Settings > Planning.
#[derive(Clone, Debug, Default)]
pub struct StudyHours {
    pub windows: Vec<StudyWindow>,
    pub protected_rows: Vec<ProtectedRow>,
    pub dirty: bool,
    pub error: String,
}

impl StudyHours {
    pub fn new() -> Self {
        Self::default()
    }

    fn touch(&mut self) {
        self.dirty = true;
        self.error.clear();
    }

    pub fn load(&mut self, prefs: &Value) -> EngineResult<()> {
        let Value::Object(map) = prefs else {
            return Err(type_error(format!(
                "prefs must be a dict, got {}",
                type_name(prefs)
            )));
        };
        let mut windows = Vec::new();
        if let Some(Value::Array(items)) = map.get("work_windows") {
            for item in items {
                let Value::Object(row) = item else {
                    return Err(type_error(format!(
                        "work_windows item must be a dict, got {}",
                        type_name(item)
                    )));
                };
                windows.push(StudyWindow {
                    days: sorted_days_from_value(row.get("days"))?,
                    start: required_string(row, "start")?.to_string(),
                    end: required_string(row, "end")?.to_string(),
                    subject: optional_text(row, "subject"),
                });
            }
        }
        let mut protected_rows = Vec::new();
        if let Some(Value::Array(items)) = map.get("protected") {
            for item in items {
                let Value::Object(row) = item else {
                    return Err(type_error(format!(
                        "protected item must be a dict, got {}",
                        type_name(item)
                    )));
                };
                let start = required_string(row, "start")?.to_string();
                let dur_val = row
                    .get("duration_min")
                    .ok_or_else(|| EngineError::key("duration_min"))?;
                let duration_min = parse_py_int(dur_val).ok_or_else(|| {
                    type_error(format!(
                        "duration_min must be an int, got {}",
                        type_name(dur_val)
                    ))
                })?;
                let end_min = hhmm_to_minutes(&start)? + duration_min;
                let end = if end_min < 1440 {
                    minutes_to_hhmm(end_min)
                } else {
                    "24:00".to_string()
                };
                protected_rows.push(ProtectedRow {
                    days: sorted_days_from_value(row.get("days"))?,
                    kind: required_string(row, "kind")?.to_string(),
                    start,
                    end,
                    title: optional_text(row, "title"),
                });
            }
        }
        self.windows = windows;
        self.protected_rows = protected_rows;
        self.dirty = false;
        self.error.clear();
        Ok(())
    }

    pub fn load_if_clean(&mut self, prefs: &Value) -> EngineResult<()> {
        if !self.dirty {
            self.load(prefs)?;
        }
        Ok(())
    }

    pub fn add_window(&mut self, row: Option<&Value>) -> EngineResult<()> {
        if self.windows.len() >= AVAILABILITY_LIMIT as usize {
            self.error = format!("Up to {AVAILABILITY_LIMIT} sets of study hours.");
            return Ok(());
        }
        let window = match row {
            None | Some(Value::Null) => StudyWindow {
                days: vec![0, 1, 2, 3, 4],
                start: "16:00".to_string(),
                end: "18:00".to_string(),
                subject: String::new(),
            },
            Some(Value::Object(map)) if map.is_empty() => StudyWindow {
                days: vec![0, 1, 2, 3, 4],
                start: "16:00".to_string(),
                end: "18:00".to_string(),
                subject: String::new(),
            },
            Some(Value::Object(map)) => {
                // Keep caller's days order as-is on add_window, matching {**deepcopy(row), "subject": ""}.
                let days = match map.get("days") {
                    Some(Value::Array(items)) => items
                        .iter()
                        .map(|item| {
                            parse_py_int(item).ok_or_else(|| {
                                type_error(format!("day must be an int, got {}", type_name(item)))
                            })
                        })
                        .collect::<EngineResult<Vec<i64>>>()?,
                    Some(other) => {
                        return Err(type_error(format!(
                            "days must be a list, got {}",
                            type_name(other)
                        )));
                    }
                    None => return Err(EngineError::key("days")),
                };
                StudyWindow {
                    days,
                    start: required_string(map, "start")?.to_string(),
                    end: required_string(map, "end")?.to_string(),
                    subject: String::new(),
                }
            }
            Some(other) => {
                return Err(type_error(format!(
                    "row must be a dict or None, got {}",
                    type_name(other)
                )));
            }
        };
        self.windows.push(window);
        self.touch();
        Ok(())
    }

    pub fn add_preset(&mut self, name: &str) -> bool {
        let Some(&(_, days, start, end)) = WORK_WINDOW_PRESETS
            .iter()
            .find(|&&(label, ..)| label == name)
        else {
            return false;
        };
        if self.windows.len() >= AVAILABILITY_LIMIT as usize {
            self.error = format!("Up to {AVAILABILITY_LIMIT} sets of study hours.");
            return true;
        }
        self.windows.push(StudyWindow {
            days: days.to_vec(),
            start: start.to_string(),
            end: end.to_string(),
            subject: String::new(),
        });
        self.touch();
        true
    }

    pub fn add_protected(&mut self) {
        if self.protected_rows.len() >= AVAILABILITY_LIMIT as usize {
            self.error = format!("Up to {AVAILABILITY_LIMIT} protected times.");
            return;
        }
        self.protected_rows.push(ProtectedRow {
            days: vec![0, 1, 2, 3, 4],
            kind: "downtime".to_string(),
            start: "17:00".to_string(),
            end: "18:00".to_string(),
            title: String::new(),
        });
        self.touch();
    }

    pub fn remove(&mut self, table: &str, index: i64) {
        let Ok(idx) = usize::try_from(index) else {
            return;
        };
        match table {
            "windows" if idx < self.windows.len() => {
                self.windows.remove(idx);
                self.touch();
            }
            "protected" if idx < self.protected_rows.len() => {
                self.protected_rows.remove(idx);
                self.touch();
            }
            _ => {}
        }
    }

    pub fn toggle_day(&mut self, table: &str, index: i64, day: i64) {
        let Ok(idx) = usize::try_from(index) else {
            return;
        };
        if !(0..=6).contains(&day) {
            return;
        }
        match table {
            "windows" if idx < self.windows.len() => {
                self.windows[idx].days = toggle_days(&self.windows[idx].days, day);
                self.touch();
            }
            "protected" if idx < self.protected_rows.len() => {
                self.protected_rows[idx].days = toggle_days(&self.protected_rows[idx].days, day);
                self.touch();
            }
            _ => {}
        }
    }

    pub fn set_time(&mut self, table: &str, index: i64, field: &str, text: &str) {
        let Ok(idx) = usize::try_from(index) else {
            return;
        };
        if field != "start" && field != "end" {
            return;
        }
        let valid_index = match table {
            "windows" => idx < self.windows.len(),
            "protected" => idx < self.protected_rows.len(),
            _ => false,
        };
        if !valid_index {
            return;
        }
        let Some(clock) = grid_clock(text, field == "end") else {
            self.error = STUDY_TIME_ERROR.to_string();
            return;
        };
        if field == "start" && clock == "24:00" {
            self.error = STUDY_TIME_ERROR.to_string();
            return;
        }
        match (table, field) {
            ("windows", "start") => self.windows[idx].start = clock,
            ("windows", "end") => self.windows[idx].end = clock,
            ("protected", "start") => self.protected_rows[idx].start = clock,
            ("protected", "end") => self.protected_rows[idx].end = clock,
            _ => return,
        }
        self.touch();
    }

    pub fn set_text(&mut self, table: &str, index: i64, field: &str, text: &str) {
        let Ok(idx) = usize::try_from(index) else {
            return;
        };
        if field != "subject" && field != "title" {
            return;
        }
        let trimmed: String = text.trim().chars().take(40).collect();
        match table {
            "windows" if idx < self.windows.len() => {
                if field == "subject" {
                    self.windows[idx].subject = trimmed;
                }
                self.touch();
            }
            "protected" if idx < self.protected_rows.len() => {
                if field == "title" {
                    self.protected_rows[idx].title = trimmed;
                }
                self.touch();
            }
            _ => {}
        }
    }

    pub fn set_kind(&mut self, index: i64, kind: &str) {
        let Ok(idx) = usize::try_from(index) else {
            return;
        };
        if idx < self.protected_rows.len() && PROTECTED_KINDS.contains(&kind) {
            self.protected_rows[idx].kind = kind.to_string();
            self.touch();
        }
    }

    pub fn after_save(&mut self, ok: bool) {
        if ok {
            self.dirty = false;
            self.error.clear();
        }
    }

    pub fn problem(&self) -> EngineResult<String> {
        for row in &self.windows {
            if row.days.is_empty() {
                return Ok(NO_DAY_ERROR.to_string());
            }
            if clock_minutes(&row.end)? <= clock_minutes(&row.start)? {
                return Ok(end_after_start_words(&hhmm_text(&row.start)?));
            }
        }
        for row in &self.protected_rows {
            if row.days.is_empty() {
                return Ok(NO_DAY_ERROR.to_string());
            }
            if clock_minutes(&row.end)? <= clock_minutes(&row.start)? {
                return Ok(end_after_start_words(&hhmm_text(&row.start)?));
            }
        }
        for day in 0..7 {
            let mut spans: Vec<(i64, i64)> = Vec::new();
            for row in &self.protected_rows {
                if row.days.contains(&day) {
                    spans.push((clock_minutes(&row.start)?, clock_minutes(&row.end)?));
                }
            }
            spans.sort_unstable();
            for pair in spans.windows(2) {
                if pair[1].0 < pair[0].1 {
                    return Ok(format!(
                        "That overlaps another protected time on {}.",
                        DAY_FULL[day as usize]
                    ));
                }
            }
        }
        Ok(String::new())
    }

    pub fn saved_windows(&self) -> Vec<Value> {
        self.windows
            .iter()
            .map(|row| {
                let mut days = row.days.clone();
                days.sort_unstable();
                let mut obj = Map::new();
                obj.insert("days".into(), json!(days));
                obj.insert("start".into(), json!(row.start));
                obj.insert("end".into(), json!(row.end));
                if !row.subject.is_empty() {
                    obj.insert("subject".into(), json!(row.subject));
                }
                Value::Object(obj)
            })
            .collect()
    }

    pub fn saved_protected(&self) -> EngineResult<Vec<Value>> {
        let mut out = Vec::with_capacity(self.protected_rows.len());
        for row in &self.protected_rows {
            let mut days = row.days.clone();
            days.sort_unstable();
            let mut obj = Map::new();
            obj.insert("days".into(), json!(days));
            obj.insert("kind".into(), json!(row.kind));
            obj.insert("start".into(), json!(row.start));
            obj.insert(
                "duration_min".into(),
                json!(clock_minutes(&row.end)? - clock_minutes(&row.start)?),
            );
            if !row.title.is_empty() {
                obj.insert("title".into(), json!(row.title));
            }
            out.push(Value::Object(obj));
        }
        Ok(out)
    }

    pub fn window_rows(&self) -> EngineResult<Vec<Value>> {
        let mut out = Vec::with_capacity(self.windows.len());
        for row in &self.windows {
            out.push(json!({
                "days": row.days,
                "start": hhmm_text(&row.start)?,
                "end": hhmm_text(&row.end)?,
                "subject": row.subject,
            }));
        }
        Ok(out)
    }

    pub fn protected_view(&self) -> EngineResult<Vec<Value>> {
        let mut out = Vec::with_capacity(self.protected_rows.len());
        for row in &self.protected_rows {
            out.push(json!({
                "days": row.days,
                "kind": row.kind,
                "kindLabel": protected_label(&row.kind),
                "start": hhmm_text(&row.start)?,
                "end": hhmm_text(&row.end)?,
                "title": row.title,
            }));
        }
        Ok(out)
    }

    pub fn raw_windows_json(&self) -> Vec<Value> {
        self.windows
            .iter()
            .map(|row| {
                json!({
                    "days": row.days,
                    "start": row.start,
                    "end": row.end,
                    "subject": row.subject,
                })
            })
            .collect()
    }

    pub fn raw_protected_json(&self) -> Vec<Value> {
        self.protected_rows
            .iter()
            .map(|row| {
                json!({
                    "days": row.days,
                    "kind": row.kind,
                    "start": row.start,
                    "end": row.end,
                    "title": row.title,
                })
            })
            .collect()
    }
}

/// The usual School days and times edited in Settings > Planning.
#[derive(Clone, Debug)]
pub struct SchoolHours {
    pub days: Vec<i64>,
    pub start: String,
    pub end: String,
    pub exists: bool,
    pub dirty: bool,
    pub error: String,
}

impl Default for SchoolHours {
    fn default() -> Self {
        Self::new()
    }
}

impl SchoolHours {
    pub fn new() -> Self {
        Self {
            days: vec![0, 1, 2, 3, 4],
            start: "08:00".to_string(),
            end: "15:00".to_string(),
            exists: false,
            dirty: false,
            error: String::new(),
        }
    }

    pub fn load(&mut self, school: Option<&Value>) -> EngineResult<()> {
        match school {
            None | Some(Value::Null) => {
                self.exists = false;
                self.days = vec![0, 1, 2, 3, 4];
                self.start = "08:00".to_string();
                self.end = "15:00".to_string();
            }
            Some(Value::Object(map)) => {
                self.exists = true;
                self.days = sorted_days_from_value(map.get("days"))?;
                self.start = match map.get("start") {
                    Some(val) if truthy(Some(val)) => py_str(val),
                    _ => "08:00".to_string(),
                };
                let duration = truthy_int(map.get("duration_min"), 390);
                let end_min = hhmm_to_minutes(&self.start)? + duration;
                self.end = if end_min < 1440 {
                    minutes_to_hhmm(end_min)
                } else {
                    "24:00".to_string()
                };
            }
            Some(other) => {
                return Err(type_error(format!(
                    "school must be a dict or None, got {}",
                    type_name(other)
                )));
            }
        }
        self.dirty = false;
        self.error.clear();
        Ok(())
    }

    pub fn load_if_clean(&mut self, school: Option<&Value>) -> EngineResult<()> {
        if !self.dirty {
            self.load(school)?;
        }
        Ok(())
    }

    pub fn toggle_day(&mut self, day: i64) {
        if (0..=6).contains(&day) {
            self.days = toggle_days(&self.days, day);
            self.dirty = true;
            self.error.clear();
        }
    }

    pub fn set_time(&mut self, field: &str, text: &str) {
        let clock = grid_clock(text, field == "end");
        let valid_field = field == "start" || field == "end";
        let Some(clock) = clock.filter(|c| valid_field && !(field == "start" && c == "24:00"))
        else {
            self.error = SCHOOL_TIME_ERROR.to_string();
            return;
        };
        if field == "start" {
            self.start = clock;
        } else {
            self.end = clock;
        }
        self.dirty = true;
        self.error.clear();
    }

    pub fn minutes(&self) -> EngineResult<i64> {
        Ok(clock_minutes(&self.end)? - clock_minutes(&self.start)?)
    }

    pub fn problem(&self) -> EngineResult<String> {
        if !self.days.is_empty() && self.minutes()? <= 0 {
            return Ok(end_after_start_words(&hhmm_text(&self.start)?));
        }
        Ok(String::new())
    }
}

/// Off/5/10/15 reminder choices; keeps an unusual legal saved lead (0..=120) visible.
pub fn reminder_state(prefs: &Map<String, Value>) -> (String, Vec<Value>) {
    let mut chips = vec![
        json!({"label": "Off", "value": "off"}),
        json!({"label": "5m", "value": "5"}),
        json!({"label": "10m", "value": "10"}),
        json!({"label": "15m", "value": "15"}),
    ];
    let lead = prefs
        .get("reminder_lead_min")
        .filter(|val| !val.is_null())
        .and_then(parse_py_int);
    if prefs.get("reminders_enabled") == Some(&Value::Bool(false)) {
        return ("off".to_string(), chips);
    }
    if let Some(value) = lead {
        if matches!(value, 5 | 10 | 15) {
            return (value.to_string(), chips);
        }
        if (0..=LEAD_MAX).contains(&value) {
            chips.push(json!({"label": format!("{value}m"), "value": value.to_string()}));
            return (value.to_string(), chips);
        }
    }
    (String::new(), chips)
}

/// Focus timer view projection (preset id or "custom", lengths, step/min under auto-split).
pub fn timer_state(prefs: &Map<String, Value>, custom_open: bool) -> Value {
    let work = truthy_int(prefs.get("timer_work_min"), 30);
    let rest = truthy_int(prefs.get("timer_break_min"), 15);
    let long = truthy_int(prefs.get("timer_long_break_min"), 30);
    let every = truthy_int(prefs.get("timer_long_break_every"), 4);
    let mut chosen = "custom".to_string();
    let mut choices: Vec<Value> = Vec::with_capacity(timer_presets().len() + 1);
    for item in timer_presets() {
        let id = item.get("id").and_then(Value::as_str).unwrap_or("");
        let label = item.get("label").and_then(Value::as_str).unwrap_or("");
        choices.push(json!({"label": label, "value": id}));
        if chosen == "custom"
            && item.get("timer_work_min").and_then(Value::as_i64) == Some(work)
            && item.get("timer_break_min").and_then(Value::as_i64) == Some(rest)
            && item.get("timer_long_break_min").and_then(Value::as_i64) == Some(long)
            && item.get("timer_long_break_every").and_then(Value::as_i64) == Some(every)
        {
            chosen = id.to_string();
        }
    }
    choices.push(json!({"label": "Custom", "value": "custom"}));
    if custom_open {
        chosen = "custom".to_string();
    }
    let split = prefs.get("auto_split_pomodoro") == Some(&Value::Bool(true));
    let step = if split { 15 } else { 1 };
    json!({
        "timerPreset": chosen,
        "timerChoices": choices,
        "timerWork": work,
        "timerBreak": rest,
        "timerLong": long,
        "timerEvery": every,
        "timerStep": step,
        "timerFrom": step,
    })
}

/// Round focus timer lengths to the 15-minute grid when enabling auto-split.
pub fn round_to_grid(updates: &mut Map<String, Value>, prefs: &Map<String, Value>) -> bool {
    let mut moved = false;
    for &(key, field, _low, high, default) in &TIMER_LENGTHS {
        if key == "every" {
            continue;
        }
        let have = match updates.get(field) {
            Some(val) if truthy(Some(val)) => parse_py_int(val).unwrap_or(default),
            _ => truthy_int(prefs.get(field), default),
        };
        let snapped = snap_minutes(have, 1, high);
        if snapped != have {
            updates.insert(field.to_string(), json!(snapped));
            moved = true;
        }
    }
    moved
}

/// Join the server's `spotify` and `duplicate` reminder-limit sentences.
pub fn reminder_limits(limits: &Value) -> String {
    let Value::Object(map) = limits else {
        return String::new();
    };
    let part = |key: &str| match map.get(key) {
        Some(value) => py_str(value),
        None => String::new(),
    };
    format!("{} {}", part("spotify"), part("duplicate"))
        .trim()
        .to_string()
}

/// Find the usual School repeat in `repeats`, or None.
pub fn school_block(repeats: &[Value]) -> Option<Value> {
    repeats
        .iter()
        .find(|item| item.get("id").and_then(Value::as_str) == Some(SETUP_SCHOOL_ID))
        .cloned()
}

/// `'This week: no School on Wednesday.'` for the usual School, or `""`.
pub fn this_week_line_for_school(
    blocks: &[Value],
    repeats: &[Value],
    saved_prefs: &Map<String, Value>,
    week_start: &str,
) -> String {
    let Some(school) = school_block(repeats) else {
        return String::new();
    };
    if week_start.is_empty() {
        return String::new();
    }
    let clock_24h = saved_prefs.get("clock_24h") == Some(&Value::Bool(true));
    this_week_line_on_shown_week(week_start, blocks, &[school], clock_24h)
        .ok()
        .flatten()
        .unwrap_or_default()
}

/// Plan the repeat update, delete, error, or clean no-op for `saveSchoolHours`.
pub fn save_school_hours_plan(school: &SchoolHours, repeats: &[Value]) -> EngineResult<Value> {
    let problem = school.problem()?;
    if !problem.is_empty() {
        return Ok(json!({"kind": "error", "error": problem}));
    }
    let usual = school_block(repeats);
    if school.days.is_empty() {
        if usual.is_some() {
            let after: Vec<Value> = repeats
                .iter()
                .filter(|item| item.get("id").and_then(Value::as_str) != Some(SETUP_SCHOOL_ID))
                .cloned()
                .collect();
            return Ok(json!({
                "kind": "delete",
                "repeats": after,
                "label": SCHOOL_DELETE_LABEL,
                "notice": SCHOOL_DELETED_NOTICE,
            }));
        }
        return Ok(json!({"kind": "noop_clean"}));
    }
    let mut made = match &usual {
        Some(Value::Object(map)) => map.clone(),
        _ => {
            let mut base = Map::new();
            base.insert("id".into(), json!(SETUP_SCHOOL_ID));
            base.insert("kind".into(), json!("locked"));
            base.insert("title".into(), json!("School"));
            base.insert("category".into(), json!("class"));
            base
        }
    };
    let mut days = school.days.clone();
    days.sort_unstable();
    let duration_min = school.minutes()?;
    made.insert("days".into(), json!(days));
    made.insert("start".into(), json!(school.start));
    made.insert("duration_min".into(), json!(duration_min));
    let made_val = Value::Object(made);
    if let Some((_field, message)) = block_sheet_problem(&made_val) {
        return Ok(json!({"kind": "error", "error": message}));
    }
    let after: Vec<Value> = if usual.is_some() {
        repeats
            .iter()
            .map(|item| {
                if item.get("id").and_then(Value::as_str) == Some(SETUP_SCHOOL_ID) {
                    made_val.clone()
                } else {
                    item.clone()
                }
            })
            .collect()
    } else {
        let mut next = Vec::with_capacity(repeats.len() + 1);
        next.push(made_val);
        next.extend(repeats.iter().cloned());
        next
    };
    let start_text = hhmm_text(&school.start)?;
    let end_min = clock_minutes(&school.start)? + duration_min;
    let end_hhmm = if end_min < 1440 {
        minutes_to_hhmm(end_min)
    } else {
        "24:00".to_string()
    };
    let end_text = hhmm_text(&end_hhmm)?;
    Ok(json!({
        "kind": "save",
        "repeats": after,
        "label": SCHOOL_EDIT_LABEL,
        "notice": format!("School now {start_text}\u{2013}{end_text} every week"),
    }))
}

/// Sound choice for Settings > Alerts' Play button (parity: Spotify link if set, else Chime).
pub fn play_tone_plan(prefs: &Map<String, Value>) -> Value {
    let tone = match prefs.get("alarm_tone") {
        Some(value) if truthy(Some(value)) => py_str(value),
        _ => FALLBACK_SOUND.to_string(),
    };
    let (spotify_link, bell_tone) = if tone == "spotify" {
        let link = prefs
            .get("default_spotify_url")
            .filter(|val| truthy(Some(val)))
            .map(py_str);
        (link, FALLBACK_SOUND.to_string())
    } else {
        (None, tone)
    };
    let volume = prefs
        .get("alert_volume")
        .filter(|val| !val.is_null())
        .and_then(parse_py_int)
        .unwrap_or(80);
    json!({
        "spotifyLink": spotify_link,
        "bellTone": bell_tone,
        "volume": volume,
        "noSoundNotice": NO_SOUND,
    })
}

fn action_noop() -> Value {
    json!({"kind": "noop", "notice": Value::Null, "updates": Value::Null, "login": Value::Null})
}

fn action_publish(notice: Option<&str>) -> Value {
    json!({"kind": "publish", "notice": notice, "updates": Value::Null, "login": Value::Null})
}

fn action_write(updates: Map<String, Value>, login: Option<bool>) -> Value {
    json!({
        "kind": "write",
        "notice": Value::Null,
        "updates": Value::Object(updates),
        "login": login,
    })
}

/// Optimistic preference write state machine and setter state for `SettingsBridge`.
#[derive(Clone, Debug, Default)]
pub struct SettingsPrefsState {
    pub unsaved: Map<String, Value>,
    pub write_seq: i64,
    pub failed_at: i64,
    pub timer_custom: bool,
    pub timer_note: String,
    pub spotify_error: String,
}

impl SettingsPrefsState {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn effective_prefs(&self, saved: &Map<String, Value>) -> Map<String, Value> {
        let mut merged = saved.clone();
        for (key, value) in &self.unsaved {
            merged.insert(key.clone(), value.clone());
        }
        merged
    }

    pub fn begin_write(&mut self, updates: &Map<String, Value>) -> i64 {
        for (key, value) in updates {
            self.unsaved.insert(key.clone(), value.clone());
        }
        self.write_seq += 1;
        self.write_seq
    }

    fn settle_write(&mut self, updates: &Map<String, Value>) {
        // A newer choice for the same setting is still on its way and keeps showing.
        for (name, value) in updates {
            if self.unsaved.get(name) == Some(value) {
                self.unsaved.shift_remove(name);
            }
        }
    }

    pub fn finish_write(
        &mut self,
        seq: i64,
        updates: &Map<String, Value>,
        ok: bool,
        login: Option<bool>,
    ) -> Value {
        self.settle_write(updates);
        if ok {
            // Keep an earlier failure notice visible when an already-queued sibling write succeeds.
            let notice = if seq > self.failed_at {
                Value::String(String::new())
            } else {
                Value::Null
            };
            json!({
                "applyLogin": login,
                "refresh": true,
                "notice": notice,
            })
        } else {
            self.failed_at = self.write_seq;
            json!({
                "applyLogin": Value::Null,
                "refresh": false,
                "notice": SAVE_REFUSED,
            })
        }
    }

    pub fn after_dispatch(
        &mut self,
        accepted: bool,
        updates: &Map<String, Value>,
    ) -> Option<&'static str> {
        if accepted {
            return None;
        }
        self.settle_write(updates);
        self.failed_at = self.write_seq;
        Some(SAVE_REFUSED)
    }

    pub fn set_clock(&self, on: bool) -> Value {
        if has_field(PREFERENCE_FIELDS, "clock_24h") {
            let mut updates = Map::new();
            updates.insert("clock_24h".into(), json!(on));
            action_write(updates, None)
        } else {
            action_noop()
        }
    }

    pub fn set_focus_audio(&self, value: &str) -> Value {
        if AUDIO.iter().any(|(_, v)| *v == value) && has_field(PREFERENCE_FIELDS, "focus_audio") {
            let mut updates = Map::new();
            updates.insert("focus_audio".into(), json!(value));
            action_write(updates, None)
        } else {
            action_noop()
        }
    }

    pub fn set_spotify(&mut self, text: &str) -> Value {
        if !has_field(PREFERENCE_FIELDS, "default_spotify_url") {
            return action_noop();
        }
        let raw = text.trim();
        let link = match valid_spotify_url(Some(raw)) {
            Ok(parsed) => parsed,
            Err(_) => {
                self.spotify_error = SPOTIFY_LINK_ERROR.to_string();
                return action_publish(None);
            }
        };
        self.spotify_error.clear();
        let mut updates = Map::new();
        updates.insert("default_spotify_url".into(), json!(link));
        action_write(updates, None)
    }

    pub fn set_reminder(&self, value: &str) -> Value {
        if !REMINDERS.contains(&value) {
            return action_noop();
        }
        let mut updates = Map::new();
        if value == "off" {
            updates.insert("reminders_enabled".into(), json!(false));
        } else {
            updates.insert("reminders_enabled".into(), json!(true));
            if let Ok(lead) = value.parse::<i64>() {
                updates.insert("reminder_lead_min".into(), json!(lead));
            }
        }
        action_write(updates, None)
    }

    pub fn set_reminder_lead(&self, minutes: Option<i64>) -> Value {
        let Some(value) = minutes.filter(|v| (0..=LEAD_MAX).contains(v)) else {
            return action_publish(Some(SAVE_REFUSED));
        };
        let mut updates = Map::new();
        updates.insert("reminder_lead_min".into(), json!(value));
        action_write(updates, None)
    }

    pub fn set_timer_preset(&mut self, value: &str) -> Value {
        if !has_field(PREFERENCE_FIELDS, "timer_work_min") {
            return action_noop();
        }
        if value == "custom" {
            self.timer_custom = true;
            return action_publish(None);
        }
        let Some(item) = timer_presets()
            .iter()
            .find(|row| row.get("id").and_then(Value::as_str) == Some(value))
        else {
            return action_noop();
        };
        self.timer_custom = false;
        self.timer_note.clear();
        let mut updates = Map::new();
        for field in [
            "timer_work_min",
            "timer_break_min",
            "timer_long_break_min",
            "timer_long_break_every",
        ] {
            if let Some(val) = item.get(field) {
                updates.insert(field.into(), val.clone());
            }
        }
        action_write(updates, None)
    }

    pub fn set_timer_length(
        &mut self,
        key: &str,
        value: Option<i64>,
        saved_prefs: &Map<String, Value>,
    ) -> Value {
        let Some(&(_, field, low, high, _)) = TIMER_LENGTHS.iter().find(|&&(k, ..)| k == key)
        else {
            return action_noop();
        };
        if !has_field(PREFERENCE_FIELDS, "timer_work_min") {
            return action_noop();
        }
        // Build on in-flight preference edits as well as saved ones so rapid toggles stay consistent.
        let effective = self.effective_prefs(saved_prefs);
        let split = effective.get("auto_split_pomodoro") == Some(&Value::Bool(true));
        let Some(num) = value
            .filter(|&v| (low..=high).contains(&v) && !(split && key != "every" && v % 15 != 0))
        else {
            return action_publish(Some(SAVE_REFUSED));
        };
        self.timer_custom = true;
        self.timer_note.clear();
        let mut updates = Map::new();
        updates.insert(field.into(), json!(num));
        action_write(updates, None)
    }

    pub fn set_auto_split(&mut self, on: bool, saved_prefs: &Map<String, Value>) -> Value {
        if !has_field(PREFERENCE_FIELDS, "auto_split_pomodoro") {
            return action_noop();
        }
        let mut updates = Map::new();
        updates.insert("auto_split_pomodoro".into(), json!(on));
        self.timer_note.clear();
        let effective = self.effective_prefs(saved_prefs);
        if on && round_to_grid(&mut updates, &effective) {
            self.timer_note = formatted_split_rounded();
        }
        action_write(updates, None)
    }

    pub fn set_bool_field(&self, field: &str, on: bool) -> Value {
        if has_field(PREFERENCE_FIELDS, field) {
            let mut updates = Map::new();
            updates.insert(field.into(), json!(on));
            action_write(updates, None)
        } else {
            action_noop()
        }
    }

    pub fn set_tone(&self, value: &str) -> Value {
        if SOUNDS.contains(&value) && has_field(PREFERENCE_FIELDS, "alarm_tone") {
            let mut updates = Map::new();
            updates.insert("alarm_tone".into(), json!(value));
            action_write(updates, None)
        } else {
            action_noop()
        }
    }

    pub fn set_volume(&self, value: Option<i64>) -> Value {
        if !has_field(PREFERENCE_FIELDS, "alert_volume") {
            return action_noop();
        }
        let Some(num) = value.filter(|v| (0..=100).contains(v)) else {
            return action_publish(Some(SAVE_REFUSED));
        };
        let mut updates = Map::new();
        updates.insert("alert_volume".into(), json!(num));
        action_write(updates, None)
    }

    pub fn set_accent(&self, name: &str) -> Value {
        if ACCENTS.contains(&name) && has_field(PREFERENCE_FIELDS, "accent") {
            let mut updates = Map::new();
            updates.insert("accent".into(), json!(name));
            action_write(updates, None)
        } else {
            action_noop()
        }
    }

    pub fn set_font(&self, name: &str) -> Value {
        if FONTS.contains(&name) {
            json!({"kind": "font", "font": name, "notice": Value::Null, "updates": Value::Null, "login": Value::Null})
        } else {
            action_noop()
        }
    }

    pub fn set_split(&self, on: bool, caps: &Capabilities) -> Value {
        let Some(field) = &caps.split else {
            return action_noop();
        };
        let mut updates = Map::new();
        updates.insert(field.clone(), json!(on));
        action_write(updates, None)
    }

    pub fn set_cutoff(&self, value: &str) -> Value {
        if !has_field(PREFERENCE_FIELDS, "day_cutoff") {
            return action_noop();
        }
        if !value.is_empty() && !CUTOFFS.contains(&value) {
            return action_noop();
        }
        let mut updates = Map::new();
        updates.insert(
            "day_cutoff".into(),
            if value.is_empty() {
                Value::Null
            } else {
                json!(value)
            },
        );
        action_write(updates, None)
    }

    pub fn set_buffer(&self, minutes: i64, caps: &Capabilities) -> Value {
        let Some(field) = &caps.buffer else {
            return action_noop();
        };
        if !matches!(minutes, 0 | 15 | 30) {
            return action_noop();
        }
        let mut updates = Map::new();
        updates.insert(field.clone(), json!(minutes));
        action_write(updates, None)
    }

    pub fn set_week_start(&self, value: &str) -> Value {
        if WEEK_STARTS.contains(&value) {
            json!({"kind": "week_start", "weekStart": value, "notice": Value::Null, "updates": Value::Null, "login": Value::Null})
        } else {
            action_noop()
        }
    }

    pub fn set_drag_step(&self, minutes: i64) -> Value {
        if has_field(PREFERENCE_FIELDS, "drag_step_min") && DRAG_STEPS.contains(&minutes) {
            let mut updates = Map::new();
            updates.insert("drag_step_min".into(), json!(minutes));
            action_write(updates, None)
        } else {
            action_noop()
        }
    }

    pub fn set_urgent(&self, on: bool, caps: &Capabilities) -> Value {
        let Some(field) = &caps.urgent else {
            return action_noop();
        };
        let mut updates = Map::new();
        updates.insert(field.clone(), json!(on));
        action_write(updates, None)
    }

    pub fn set_weekend_free(&self, on: bool, caps: &Capabilities) -> Value {
        let Some(field) = &caps.weekend_free else {
            return action_noop();
        };
        let mut updates = Map::new();
        updates.insert(field.clone(), json!(on));
        action_write(updates, None)
    }

    pub fn set_show_weekends(&self, on: bool, caps: &Capabilities) -> Value {
        let Some(field) = &caps.show_weekends else {
            return action_noop();
        };
        let mut updates = Map::new();
        updates.insert(field.clone(), json!(on));
        action_write(updates, None)
    }

    pub fn set_start_at_login(&self, on: bool) -> Value {
        if has_field(PREFERENCE_FIELDS, "start_at_login") {
            let mut updates = Map::new();
            updates.insert("start_at_login".into(), json!(on));
            action_write(updates, Some(on))
        } else {
            action_noop()
        }
    }

    pub fn set_animations(&self, value: &str) -> Value {
        if ANIMATIONS.iter().any(|(_, v)| *v == value) && has_field(PREFERENCE_FIELDS, "motion") {
            let mut updates = Map::new();
            updates.insert("motion".into(), json!(value));
            action_write(updates, None)
        } else {
            action_noop()
        }
    }

    pub fn set_open_on(&self, value: &str) -> Value {
        if OPEN_ON.iter().any(|(_, v)| *v == value)
            && has_field(PREFERENCE_FIELDS, "preferred_view")
        {
            let mut updates = Map::new();
            updates.insert("preferred_view".into(), json!(value));
            action_write(updates, None)
        } else {
            action_noop()
        }
    }

    pub fn set_planning_style(&self, value: &str) -> Value {
        if PLANNING_STYLES.iter().any(|(v, _, _)| *v == value)
            && has_field(PREFERENCE_FIELDS, "planning_style")
        {
            let mut updates = Map::new();
            updates.insert("planning_style".into(), json!(value));
            action_write(updates, None)
        } else {
            action_noop()
        }
    }

    pub fn prepare_save_study_hours(
        &self,
        study: &mut StudyHours,
        saved_prefs: &Map<String, Value>,
    ) -> EngineResult<Value> {
        let problem = study.problem()?;
        if !problem.is_empty() {
            study.error = problem;
            return Ok(json!({"kind": "error"}));
        }
        // Read in-flight cutoff edits so saving Study hours does not overwrite a just-chosen cutoff.
        let effective = self.effective_prefs(saved_prefs);
        let cutoff = match effective.get("day_cutoff") {
            Some(val) if truthy(Some(val)) => val.clone(),
            _ => Value::Null,
        };
        Ok(json!({
            "kind": "save",
            "protected": study.saved_protected()?,
            "cutoff": cutoff,
            "windows": study.saved_windows(),
        }))
    }

    #[allow(clippy::too_many_arguments)]
    pub fn build_prefs_state(
        &self,
        saved_prefs: &Map<String, Value>,
        study: &mut StudyHours,
        school: &mut SchoolHours,
        school_item: Option<&Value>,
        caps: &Capabilities,
        week_start: &str,
        this_week: &str,
        limits: &Value,
        version: &str,
        channel: &str,
    ) -> EngineResult<Value> {
        let prefs = self.effective_prefs(saved_prefs);
        let prefs_val = Value::Object(prefs.clone());
        study.load_if_clean(&prefs_val)?;
        school.load_if_clean(school_item)?;
        let (reminder, reminder_choices) = reminder_state(&prefs);
        let timer = timer_state(&prefs, self.timer_custom);
        let audio_raw = prefs
            .get("focus_audio")
            .filter(|v| truthy(Some(v)))
            .map(py_str)
            .unwrap_or_else(|| "off".to_string());
        let focus_audio = if AUDIO.iter().any(|(_, v)| *v == audio_raw) {
            audio_raw
        } else {
            "off".to_string()
        };
        let cutoff = prefs
            .get("day_cutoff")
            .filter(|v| truthy(Some(v)))
            .map(py_str)
            .unwrap_or_default();
        let mut cutoff_set: BTreeSet<String> = CUTOFFS.iter().map(|s| (*s).to_string()).collect();
        if !cutoff.is_empty() {
            cutoff_set.insert(cutoff.clone());
        }
        let mut cutoff_choices = vec![json!({"label": "No limit", "value": ""})];
        for item in cutoff_set {
            cutoff_choices.push(json!({"label": hhmm_text(&item)?, "value": item}));
        }
        let motion = prefs.get("motion").and_then(Value::as_str);
        let open_on_raw = prefs.get("preferred_view").and_then(Value::as_str);
        let alarms_raw: Vec<Value> = match prefs.get("alarms") {
            Some(Value::Array(items)) => items.clone(),
            _ => Vec::new(),
        };
        let alarms_full = alarms_raw.len() >= MAX_ALARMS as usize;
        let alarms_view = alarm_rows(&alarms_raw)?;
        let reminder_lead =
            i64::try_from(reminder_lead_min(&prefs_val, REMINDER_LEAD_DEFAULT_MIN)?)
                .unwrap_or(REMINDER_LEAD_DEFAULT_MIN);
        let tone = prefs
            .get("alarm_tone")
            .filter(|v| truthy(Some(v)))
            .map(py_str)
            .unwrap_or_else(|| FALLBACK_SOUND.to_string());
        let tones: Vec<Value> = SOUNDS
            .iter()
            .map(|name| json!({"label": tone_label(name), "value": name}))
            .collect();
        let volume = prefs
            .get("alert_volume")
            .filter(|v| !v.is_null())
            .and_then(parse_py_int)
            .unwrap_or(80);
        let work_presets: Vec<Value> = WORK_WINDOW_PRESETS
            .iter()
            .map(|&(name, ..)| json!({"name": name}))
            .collect();
        let day_names: Vec<Value> = (0..7)
            .map(|day| json!({"day": day, "short": DAYS[day], "full": DAY_FULL[day]}))
            .collect();
        let protected_kinds: Vec<Value> = PROTECTED_KINDS
            .iter()
            .map(|kind| json!({"label": protected_label(kind), "value": kind}))
            .collect();
        let split = caps
            .split
            .as_deref()
            .is_some_and(|field| truthy(prefs.get(field)));
        let buffer = match caps.buffer.as_deref() {
            Some(field) => match prefs.get(field) {
                Some(val) if parse_py_int(val) == Some(0) && !val.is_boolean() => 0,
                other => truthy_int(other, 15),
            },
            None => 15,
        };
        let drag_chosen = prefs
            .get("drag_step_min")
            .and_then(|val| if val.is_boolean() { None } else { val.as_i64() });
        let urgent = caps
            .urgent
            .as_deref()
            .is_some_and(|field| match prefs.get(field) {
                Some(val) => truthy(Some(val)),
                None => true,
            });
        let weekend_free = caps
            .weekend_free
            .as_deref()
            .is_some_and(|field| truthy(prefs.get(field)));
        let show_weekends = match caps.show_weekends.as_deref() {
            Some(field) => match prefs.get(field) {
                Some(val) => truthy(Some(val)),
                None => true,
            },
            None => true,
        };
        let animations = match motion {
            Some(m) if ANIMATIONS.iter().any(|(_, v)| *v == m) => m,
            _ => "normal",
        };
        let animation_choices: Vec<Value> = ANIMATIONS
            .iter()
            .map(|(label, value)| json!({"label": label, "value": value}))
            .collect();
        let open_on = match open_on_raw {
            Some(v) if OPEN_ON.iter().any(|(_, known)| *known == v) => v,
            _ => "week",
        };
        let open_on_choices: Vec<Value> = OPEN_ON
            .iter()
            .map(|(label, value)| json!({"label": label, "value": value}))
            .collect();
        let planning_style = prefs
            .get("planning_style")
            .filter(|v| truthy(Some(v)))
            .map(py_str)
            .unwrap_or_else(|| "suggest".to_string());
        let planning_style_choices: Vec<Value> = PLANNING_STYLES
            .iter()
            .map(|(value, label, note)| json!({"value": value, "label": label, "note": note}))
            .collect();
        let version_text = if channel == "dev" {
            format!("FlexWeek {version} (developer build)")
        } else {
            format!("FlexWeek {version}")
        };

        let mut out = Map::new();
        out.insert(
            "clock24".into(),
            json!(prefs.get("clock_24h") == Some(&Value::Bool(true))),
        );
        out.insert("focusAudio".into(), json!(focus_audio));
        out.insert(
            "spotify".into(),
            json!(
                prefs
                    .get("default_spotify_url")
                    .filter(|v| truthy(Some(v)))
                    .map(py_str)
                    .unwrap_or_default()
            ),
        );
        out.insert("spotifyError".into(), json!(self.spotify_error));
        out.insert("reminder".into(), json!(reminder));
        out.insert("reminderChoices".into(), Value::Array(reminder_choices));
        out.insert("reminderLead".into(), json!(reminder_lead));
        out.insert("reminderLeadMax".into(), json!(LEAD_MAX));
        if let Value::Object(timer_map) = timer {
            for (k, v) in timer_map {
                out.insert(k, v);
            }
        }
        out.insert("timerNote".into(), json!(self.timer_note));
        out.insert(
            "autoSplit".into(),
            json!(prefs.get("auto_split_pomodoro") == Some(&Value::Bool(true))),
        );
        out.insert(
            "autoComplete".into(),
            json!(prefs.get("focus_auto_complete") == Some(&Value::Bool(true))),
        );
        out.insert(
            "autoMute".into(),
            json!(prefs.get("focus_auto_mute") != Some(&Value::Bool(false))),
        );
        out.insert(
            "reminderSound".into(),
            json!(prefs.get("reminder_sound") != Some(&Value::Bool(false))),
        );
        out.insert("tone".into(), json!(tone));
        out.insert("alarms".into(), Value::Array(alarms_view));
        out.insert("alarmsFull".into(), json!(alarms_full));
        out.insert("alarmNote".into(), json!(ALARM_NOTE));
        out.insert("toneChoices".into(), Value::Array(tones));
        out.insert(
            "toneNote".into(),
            json!(prefs.get("alarm_tone").and_then(Value::as_str) == Some("spotify")),
        );
        out.insert(
            "dnd".into(),
            json!(prefs.get("reminder_dnd_override") == Some(&Value::Bool(true))),
        );
        out.insert("volume".into(), json!(volume));
        out.insert(
            "endChime".into(),
            json!(prefs.get("end_chime") == Some(&Value::Bool(true))),
        );
        out.insert(
            "tray".into(),
            json!(prefs.get("tray_notifications") != Some(&Value::Bool(false))),
        );
        out.insert(
            "accentChips".into(),
            json!(prefs.get("accent_chips") == Some(&Value::Bool(true))),
        );
        out.insert("workWindows".into(), Value::Array(study.window_rows()?));
        out.insert("workPresets".into(), Value::Array(work_presets));
        out.insert(
            "protectedWindows".into(),
            Value::Array(study.protected_view()?),
        );
        out.insert("studyDirty".into(), json!(study.dirty));
        out.insert("studyError".into(), json!(study.error));
        out.insert("schoolDays".into(), json!(school.days));
        out.insert("schoolStart".into(), json!(hhmm_text(&school.start)?));
        out.insert("schoolEnd".into(), json!(hhmm_text(&school.end)?));
        out.insert("schoolDirty".into(), json!(school.dirty));
        out.insert("schoolError".into(), json!(school.error));
        out.insert("schoolExists".into(), json!(school.exists));
        out.insert("thisWeek".into(), json!(this_week));
        out.insert("dayNames".into(), Value::Array(day_names));
        out.insert("protectedKinds".into(), Value::Array(protected_kinds));
        out.insert("dndNote".into(), json!(DND_NOTE));
        out.insert("trayNote".into(), json!(TRAY_NOTE));
        out.insert("blockSongNote".into(), json!(BLOCK_SONG_NOTE));
        out.insert("reminderLimits".into(), json!(reminder_limits(limits)));
        out.insert("focusAudioNote".into(), json!(FOCUS_AUDIO_NOTE));
        out.insert("spotifyHint".into(), json!(SPOTIFY_LINK_HINT));
        out.insert("spotifyRest".into(), json!(SPOTIFY_TONE_REST));
        out.insert("studyNote".into(), json!(STUDY_HOURS_LINE));
        out.insert("schoolNote".into(), json!(SCHOOL_HOURS_NOTE));
        out.insert("noStudyHours".into(), json!(NO_STUDY_HOURS));
        out.insert("noProtected".into(), json!(NO_PROTECTED));
        out.insert("noSchoolDays".into(), json!(NO_SCHOOL_DAYS));
        out.insert("limit".into(), json!(AVAILABILITY_LIMIT));
        out.insert("split".into(), json!(split));
        out.insert("cutoff".into(), json!(cutoff));
        out.insert("cutoffChoices".into(), Value::Array(cutoff_choices));
        out.insert("buffer".into(), json!(buffer));
        out.insert("dragStep".into(), json!(drag_step(drag_chosen)));
        out.insert("weekStart".into(), json!(week_start));
        out.insert("urgent".into(), json!(urgent));
        out.insert("weekendFree".into(), json!(weekend_free));
        out.insert("showWeekends".into(), json!(show_weekends));
        out.insert(
            "startAtLogin".into(),
            json!(prefs.get("start_at_login") == Some(&Value::Bool(true))),
        );
        out.insert(
            "reduceMotion".into(),
            json!(matches!(motion, Some("reduce" | "off"))),
        );
        out.insert("animations".into(), json!(animations));
        out.insert("animationChoices".into(), Value::Array(animation_choices));
        out.insert("openOn".into(), json!(open_on));
        out.insert("openOnChoices".into(), Value::Array(open_on_choices));
        out.insert(
            "showOpenOn".into(),
            json!(has_field(PREFERENCE_FIELDS, "preferred_view")),
        );
        out.insert("planningStyle".into(), json!(planning_style));
        out.insert(
            "planningStyleChoices".into(),
            Value::Array(planning_style_choices),
        );
        out.insert(
            "showPlanningStyle".into(),
            json!(has_field(PREFERENCE_FIELDS, "planning_style")),
        );
        out.insert("version".into(), json!(version_text));
        out.insert(
            "showClock".into(),
            json!(has_field(PREFERENCE_FIELDS, "clock_24h")),
        );
        out.insert(
            "showAudio".into(),
            json!(has_field(PREFERENCE_FIELDS, "focus_audio")),
        );
        out.insert(
            "showSpotify".into(),
            json!(has_field(PREFERENCE_FIELDS, "default_spotify_url")),
        );
        out.insert(
            "showReminder".into(),
            json!(
                has_field(PREFERENCE_FIELDS, "reminders_enabled")
                    && has_field(PREFERENCE_FIELDS, "reminder_lead_min")
            ),
        );
        out.insert(
            "showPomodoro".into(),
            json!(
                has_field(PREFERENCE_FIELDS, "timer_work_min")
                    && has_field(PREFERENCE_FIELDS, "timer_break_min")
            ),
        );
        out.insert("showSplit".into(), json!(caps.split.is_some()));
        out.insert(
            "showCutoff".into(),
            json!(has_field(PREFERENCE_FIELDS, "day_cutoff")),
        );
        out.insert("showBuffer".into(), json!(caps.buffer.is_some()));
        out.insert(
            "showDragStep".into(),
            json!(has_field(PREFERENCE_FIELDS, "drag_step_min")),
        );
        out.insert("showUrgent".into(), json!(caps.urgent.is_some()));
        out.insert("showWeekendFree".into(), json!(caps.weekend_free.is_some()));
        out.insert(
            "showWeekendsRow".into(),
            json!(caps.show_weekends.is_some()),
        );
        out.insert(
            "showLogin".into(),
            json!(has_field(PREFERENCE_FIELDS, "start_at_login")),
        );
        out.insert(
            "showMotion".into(),
            json!(has_field(PREFERENCE_FIELDS, "motion")),
        );
        Ok(Value::Object(out))
    }
}
