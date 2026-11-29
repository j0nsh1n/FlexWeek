//! Python bindings for Settings Part A (`flexweek_app::views::settings_prefs`): hours editors,
//! capability resolution, reminder/timer projections, optimistic write state machine, preference
//! setters, School hours save/delete planner, and test-tone sound selection.
//!
//! Every exported function and method body runs inside `guard(` and refuses wrong-shaped inputs
//! with `ValueError` or `TypeError`.

use std::sync::{Mutex, MutexGuard};

use flexweek_app::views::settings_prefs::{
    self, Capabilities, SchoolHours, SettingsPrefsState, StudyHours,
};
use pyo3::exceptions::{PyRuntimeError, PyTypeError, PyValueError};
use pyo3::prelude::*;
use pyo3::types::{PyBool, PyModule};
use serde_json::{Map, Value};

use crate::{guard, raise};

fn parse_json(text: &str, what: &str) -> PyResult<Value> {
    serde_json::from_str(text).map_err(|error| PyValueError::new_err(format!("{what}: {error}")))
}

fn parse_object(text: &str, what: &str) -> PyResult<Map<String, Value>> {
    match parse_json(text, what)? {
        Value::Object(map) => Ok(map),
        _ => Err(PyTypeError::new_err(format!(
            "{what} must be a JSON object"
        ))),
    }
}

fn parse_object_or_null(text: &str, what: &str) -> PyResult<Value> {
    match parse_json(text, what)? {
        value @ (Value::Object(_) | Value::Null) => Ok(value),
        _ => Err(PyTypeError::new_err(format!(
            "{what} must be a JSON object or null"
        ))),
    }
}

fn parse_array_or_null(text: &str, what: &str) -> PyResult<Vec<Value>> {
    match parse_json(text, what)? {
        Value::Array(items) => Ok(items),
        Value::Null => Ok(Vec::new()),
        _ => Err(PyTypeError::new_err(format!(
            "{what} must be a JSON list or null"
        ))),
    }
}

fn dump(value: &Value) -> PyResult<String> {
    serde_json::to_string(value).map_err(|error| PyValueError::new_err(format!("json: {error}")))
}

/// Extract a non-bool integer from Python (returning `None` for `bool` to match Python's
/// `isinstance(x, bool)` refusal on numeric settings).
fn py_non_bool_int(value: &Bound<'_, PyAny>) -> PyResult<Option<i64>> {
    if value.is_instance_of::<PyBool>() {
        return Ok(None);
    }
    Ok(Some(value.extract::<i64>()?))
}

#[pyclass(name = "StudyHoursCore", module = "flexweek_engine")]
pub struct StudyHoursHandle {
    state: Mutex<StudyHours>,
}

impl StudyHoursHandle {
    fn locked(&self) -> PyResult<MutexGuard<'_, StudyHours>> {
        self.state
            .lock()
            .map_err(|_| PyRuntimeError::new_err("the study hours editor failed earlier"))
    }
}

#[pymethods]
impl StudyHoursHandle {
    #[new]
    fn new() -> PyResult<Self> {
        guard(|| {
            Ok(Self {
                state: Mutex::new(StudyHours::new()),
            })
        })
    }

    #[getter]
    fn dirty(&self) -> PyResult<bool> {
        guard(|| Ok(self.locked()?.dirty))
    }

    #[setter]
    fn set_dirty(&self, value: bool) -> PyResult<()> {
        guard(|| {
            self.locked()?.dirty = value;
            Ok(())
        })
    }

    #[getter]
    fn error(&self) -> PyResult<String> {
        guard(|| Ok(self.locked()?.error.clone()))
    }

    #[setter]
    fn set_error(&self, value: String) -> PyResult<()> {
        guard(|| {
            self.locked()?.error = value;
            Ok(())
        })
    }

    fn load(&self, prefs_json: &str) -> PyResult<()> {
        guard(|| {
            let prefs = Value::Object(parse_object(prefs_json, "prefs")?);
            self.locked()?.load(&prefs).map_err(raise)
        })
    }

    fn load_if_clean(&self, prefs_json: &str) -> PyResult<()> {
        guard(|| {
            let prefs = Value::Object(parse_object(prefs_json, "prefs")?);
            self.locked()?.load_if_clean(&prefs).map_err(raise)
        })
    }

    fn add_window(&self, row_json: &str) -> PyResult<()> {
        guard(|| {
            let row = parse_object_or_null(row_json, "row")?;
            self.locked()?
                .add_window((!row.is_null()).then_some(&row))
                .map_err(raise)
        })
    }

    fn add_preset(&self, name: &str) -> PyResult<bool> {
        guard(|| Ok(self.locked()?.add_preset(name)))
    }

    fn add_protected(&self) -> PyResult<()> {
        guard(|| {
            self.locked()?.add_protected();
            Ok(())
        })
    }

    fn remove(&self, table: &str, index: i64) -> PyResult<()> {
        guard(|| {
            self.locked()?.remove(table, index);
            Ok(())
        })
    }

    fn toggle_day(&self, table: &str, index: i64, day: i64) -> PyResult<()> {
        guard(|| {
            self.locked()?.toggle_day(table, index, day);
            Ok(())
        })
    }

    fn set_time(&self, table: &str, index: i64, field: &str, text: &str) -> PyResult<()> {
        guard(|| {
            self.locked()?.set_time(table, index, field, text);
            Ok(())
        })
    }

    fn set_text(&self, table: &str, index: i64, field: &str, text: &str) -> PyResult<()> {
        guard(|| {
            self.locked()?.set_text(table, index, field, text);
            Ok(())
        })
    }

    fn set_kind(&self, index: i64, kind: &str) -> PyResult<()> {
        guard(|| {
            self.locked()?.set_kind(index, kind);
            Ok(())
        })
    }

    fn after_save(&self, ok: bool) -> PyResult<()> {
        guard(|| {
            self.locked()?.after_save(ok);
            Ok(())
        })
    }

    fn problem(&self) -> PyResult<String> {
        guard(|| self.locked()?.problem().map_err(raise))
    }

    fn saved_windows_json(&self) -> PyResult<String> {
        guard(|| dump(&Value::Array(self.locked()?.saved_windows())))
    }

    fn saved_protected_json(&self) -> PyResult<String> {
        guard(|| {
            dump(&Value::Array(
                self.locked()?.saved_protected().map_err(raise)?,
            ))
        })
    }

    fn window_rows_json(&self) -> PyResult<String> {
        guard(|| dump(&Value::Array(self.locked()?.window_rows().map_err(raise)?)))
    }

    fn protected_view_json(&self) -> PyResult<String> {
        guard(|| {
            dump(&Value::Array(
                self.locked()?.protected_view().map_err(raise)?,
            ))
        })
    }

    fn raw_windows_json(&self) -> PyResult<String> {
        guard(|| dump(&Value::Array(self.locked()?.raw_windows_json())))
    }

    fn raw_protected_json(&self) -> PyResult<String> {
        guard(|| dump(&Value::Array(self.locked()?.raw_protected_json())))
    }
}

#[pyclass(name = "SchoolHoursCore", module = "flexweek_engine")]
pub struct SchoolHoursHandle {
    state: Mutex<SchoolHours>,
}

impl SchoolHoursHandle {
    fn locked(&self) -> PyResult<MutexGuard<'_, SchoolHours>> {
        self.state
            .lock()
            .map_err(|_| PyRuntimeError::new_err("the school hours editor failed earlier"))
    }
}

#[pymethods]
impl SchoolHoursHandle {
    #[new]
    fn new() -> PyResult<Self> {
        guard(|| {
            Ok(Self {
                state: Mutex::new(SchoolHours::new()),
            })
        })
    }

    #[getter]
    fn days(&self) -> PyResult<Vec<i64>> {
        guard(|| Ok(self.locked()?.days.clone()))
    }

    #[getter]
    fn start(&self) -> PyResult<String> {
        guard(|| Ok(self.locked()?.start.clone()))
    }

    #[getter]
    fn end(&self) -> PyResult<String> {
        guard(|| Ok(self.locked()?.end.clone()))
    }

    #[getter]
    fn exists(&self) -> PyResult<bool> {
        guard(|| Ok(self.locked()?.exists))
    }

    #[getter]
    fn dirty(&self) -> PyResult<bool> {
        guard(|| Ok(self.locked()?.dirty))
    }

    #[setter]
    fn set_dirty(&self, value: bool) -> PyResult<()> {
        guard(|| {
            self.locked()?.dirty = value;
            Ok(())
        })
    }

    #[getter]
    fn error(&self) -> PyResult<String> {
        guard(|| Ok(self.locked()?.error.clone()))
    }

    #[setter]
    fn set_error(&self, value: String) -> PyResult<()> {
        guard(|| {
            self.locked()?.error = value;
            Ok(())
        })
    }

    fn load(&self, school_json: &str) -> PyResult<()> {
        guard(|| {
            let school = parse_object_or_null(school_json, "school")?;
            self.locked()?
                .load((!school.is_null()).then_some(&school))
                .map_err(raise)
        })
    }

    fn load_if_clean(&self, school_json: &str) -> PyResult<()> {
        guard(|| {
            let school = parse_object_or_null(school_json, "school")?;
            self.locked()?
                .load_if_clean((!school.is_null()).then_some(&school))
                .map_err(raise)
        })
    }

    fn toggle_day(&self, day: i64) -> PyResult<()> {
        guard(|| {
            self.locked()?.toggle_day(day);
            Ok(())
        })
    }

    fn set_time(&self, field: &str, text: &str) -> PyResult<()> {
        guard(|| {
            self.locked()?.set_time(field, text);
            Ok(())
        })
    }

    fn minutes(&self) -> PyResult<i64> {
        guard(|| self.locked()?.minutes().map_err(raise))
    }

    fn problem(&self) -> PyResult<String> {
        guard(|| self.locked()?.problem().map_err(raise))
    }
}

#[pyclass(name = "SettingsPrefsCore", module = "flexweek_engine")]
pub struct SettingsPrefsHandle {
    state: Mutex<SettingsPrefsState>,
}

impl SettingsPrefsHandle {
    fn locked(&self) -> PyResult<MutexGuard<'_, SettingsPrefsState>> {
        self.state
            .lock()
            .map_err(|_| PyRuntimeError::new_err("the settings preferences state failed earlier"))
    }
}

#[pymethods]
impl SettingsPrefsHandle {
    #[new]
    fn new() -> PyResult<Self> {
        guard(|| {
            Ok(Self {
                state: Mutex::new(SettingsPrefsState::new()),
            })
        })
    }

    fn unsaved_json(&self) -> PyResult<String> {
        guard(|| dump(&Value::Object(self.locked()?.unsaved.clone())))
    }

    fn set_unsaved_json(&self, unsaved_json: &str) -> PyResult<()> {
        guard(|| {
            let map = parse_object(unsaved_json, "unsaved")?;
            self.locked()?.unsaved = map;
            Ok(())
        })
    }

    #[getter]
    fn write_seq(&self) -> PyResult<i64> {
        guard(|| Ok(self.locked()?.write_seq))
    }

    #[setter]
    fn set_write_seq(&self, value: i64) -> PyResult<()> {
        guard(|| {
            self.locked()?.write_seq = value;
            Ok(())
        })
    }

    #[getter]
    fn failed_at(&self) -> PyResult<i64> {
        guard(|| Ok(self.locked()?.failed_at))
    }

    #[setter]
    fn set_failed_at(&self, value: i64) -> PyResult<()> {
        guard(|| {
            self.locked()?.failed_at = value;
            Ok(())
        })
    }

    #[getter]
    fn timer_custom(&self) -> PyResult<bool> {
        guard(|| Ok(self.locked()?.timer_custom))
    }

    #[setter]
    fn set_timer_custom(&self, value: bool) -> PyResult<()> {
        guard(|| {
            self.locked()?.timer_custom = value;
            Ok(())
        })
    }

    #[getter]
    fn timer_note(&self) -> PyResult<String> {
        guard(|| Ok(self.locked()?.timer_note.clone()))
    }

    #[setter]
    fn set_timer_note(&self, value: String) -> PyResult<()> {
        guard(|| {
            self.locked()?.timer_note = value;
            Ok(())
        })
    }

    #[getter]
    fn spotify_error(&self) -> PyResult<String> {
        guard(|| Ok(self.locked()?.spotify_error.clone()))
    }

    #[setter]
    fn set_spotify_error(&self, value: String) -> PyResult<()> {
        guard(|| {
            self.locked()?.spotify_error = value;
            Ok(())
        })
    }

    fn effective_prefs_json(&self, saved_json: &str) -> PyResult<String> {
        guard(|| {
            let saved = parse_object(saved_json, "prefs")?;
            let merged = self.locked()?.effective_prefs(&saved);
            dump(&Value::Object(merged))
        })
    }

    fn begin_write(&self, updates_json: &str) -> PyResult<i64> {
        guard(|| {
            let updates = parse_object(updates_json, "updates")?;
            Ok(self.locked()?.begin_write(&updates))
        })
    }

    #[pyo3(signature = (seq, updates_json, ok, login = None))]
    fn finish_write(
        &self,
        seq: i64,
        updates_json: &str,
        ok: bool,
        login: Option<bool>,
    ) -> PyResult<String> {
        guard(|| {
            let updates = parse_object(updates_json, "updates")?;
            dump(&self.locked()?.finish_write(seq, &updates, ok, login))
        })
    }

    fn after_dispatch(&self, accepted: bool, updates_json: &str) -> PyResult<Option<String>> {
        guard(|| {
            let updates = parse_object(updates_json, "updates")?;
            Ok(self
                .locked()?
                .after_dispatch(accepted, &updates)
                .map(str::to_string))
        })
    }

    fn set_clock(&self, on: bool) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_clock(on)))
    }

    fn set_focus_audio(&self, value: &str) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_focus_audio(value)))
    }

    fn set_spotify(&self, text: &str) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_spotify(text)))
    }

    fn set_reminder(&self, value: &str) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_reminder(value)))
    }

    fn set_reminder_lead(&self, minutes: &Bound<'_, PyAny>) -> PyResult<String> {
        guard(|| {
            let parsed = py_non_bool_int(minutes)?;
            dump(&self.locked()?.set_reminder_lead(parsed))
        })
    }

    fn set_timer_preset(&self, value: &str) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_timer_preset(value)))
    }

    fn set_timer_length(
        &self,
        key: &str,
        value: &Bound<'_, PyAny>,
        saved_json: &str,
    ) -> PyResult<String> {
        guard(|| {
            let parsed = py_non_bool_int(value)?;
            let saved = parse_object(saved_json, "prefs")?;
            dump(&self.locked()?.set_timer_length(key, parsed, &saved))
        })
    }

    fn set_auto_split(&self, on: bool, saved_json: &str) -> PyResult<String> {
        guard(|| {
            let saved = parse_object(saved_json, "prefs")?;
            dump(&self.locked()?.set_auto_split(on, &saved))
        })
    }

    fn set_bool_field(&self, field: &str, on: bool) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_bool_field(field, on)))
    }

    fn set_tone(&self, value: &str) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_tone(value)))
    }

    fn set_volume(&self, value: &Bound<'_, PyAny>) -> PyResult<String> {
        guard(|| {
            let parsed = py_non_bool_int(value)?;
            dump(&self.locked()?.set_volume(parsed))
        })
    }

    fn set_accent(&self, name: &str) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_accent(name)))
    }

    fn set_font(&self, name: &str) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_font(name)))
    }

    fn set_split(&self, on: bool, caps_json: &str) -> PyResult<String> {
        guard(|| {
            let caps = Capabilities::from_json(&parse_json(caps_json, "caps")?).map_err(raise)?;
            dump(&self.locked()?.set_split(on, &caps))
        })
    }

    fn set_cutoff(&self, value: &str) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_cutoff(value)))
    }

    fn set_buffer(&self, minutes: i64, caps_json: &str) -> PyResult<String> {
        guard(|| {
            let caps = Capabilities::from_json(&parse_json(caps_json, "caps")?).map_err(raise)?;
            dump(&self.locked()?.set_buffer(minutes, &caps))
        })
    }

    fn set_week_start(&self, value: &str) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_week_start(value)))
    }

    fn set_drag_step(&self, minutes: i64) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_drag_step(minutes)))
    }

    fn set_urgent(&self, on: bool, caps_json: &str) -> PyResult<String> {
        guard(|| {
            let caps = Capabilities::from_json(&parse_json(caps_json, "caps")?).map_err(raise)?;
            dump(&self.locked()?.set_urgent(on, &caps))
        })
    }

    fn set_weekend_free(&self, on: bool, caps_json: &str) -> PyResult<String> {
        guard(|| {
            let caps = Capabilities::from_json(&parse_json(caps_json, "caps")?).map_err(raise)?;
            dump(&self.locked()?.set_weekend_free(on, &caps))
        })
    }

    fn set_show_weekends(&self, on: bool, caps_json: &str) -> PyResult<String> {
        guard(|| {
            let caps = Capabilities::from_json(&parse_json(caps_json, "caps")?).map_err(raise)?;
            dump(&self.locked()?.set_show_weekends(on, &caps))
        })
    }

    fn set_start_at_login(&self, on: bool) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_start_at_login(on)))
    }

    fn set_animations(&self, value: &str) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_animations(value)))
    }

    fn set_open_on(&self, value: &str) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_open_on(value)))
    }

    fn set_planning_style(&self, value: &str) -> PyResult<String> {
        guard(|| dump(&self.locked()?.set_planning_style(value)))
    }

    fn prepare_save_study_hours(
        &self,
        study: &StudyHoursHandle,
        saved_json: &str,
    ) -> PyResult<String> {
        guard(|| {
            let saved = parse_object(saved_json, "prefs")?;
            let mut study_guard = study.locked()?;
            let plan = self
                .locked()?
                .prepare_save_study_hours(&mut study_guard, &saved)
                .map_err(raise)?;
            dump(&plan)
        })
    }

    fn play_tone_plan(&self, saved_json: &str) -> PyResult<String> {
        guard(|| {
            let saved = parse_object(saved_json, "prefs")?;
            let merged = self.locked()?.effective_prefs(&saved);
            dump(&settings_prefs::play_tone_plan(&merged))
        })
    }

    #[allow(clippy::too_many_arguments)]
    fn build_prefs_state(
        &self,
        saved_json: &str,
        study: &StudyHoursHandle,
        school: &SchoolHoursHandle,
        school_item_json: &str,
        caps_json: &str,
        week_start: &str,
        this_week: &str,
        limits_json: &str,
        version: &str,
        channel: &str,
    ) -> PyResult<String> {
        guard(|| {
            let saved = parse_object(saved_json, "prefs")?;
            let school_item = parse_object_or_null(school_item_json, "school")?;
            let caps = Capabilities::from_json(&parse_json(caps_json, "caps")?).map_err(raise)?;
            let limits = parse_json(limits_json, "limits")?;
            let mut study_guard = study.locked()?;
            let mut school_guard = school.locked()?;
            let view = self
                .locked()?
                .build_prefs_state(
                    &saved,
                    &mut study_guard,
                    &mut school_guard,
                    (!school_item.is_null()).then_some(&school_item),
                    &caps,
                    week_start,
                    this_week,
                    &limits,
                    version,
                    channel,
                )
                .map_err(raise)?;
            dump(&view)
        })
    }
}

#[pyfunction]
#[pyo3(signature = (text, end = false))]
fn settings_grid_clock(text: &str, end: bool) -> PyResult<Option<String>> {
    guard(|| Ok(settings_prefs::grid_clock(text, end)))
}

#[pyfunction]
fn settings_capabilities() -> PyResult<String> {
    guard(|| dump(&Capabilities::from_default_fields().to_json()))
}

#[pyfunction]
fn settings_static_tables() -> PyResult<String> {
    guard(|| dump(&settings_prefs::static_tables_json()))
}

#[pyfunction]
fn settings_reminder_state(prefs_json: &str) -> PyResult<(String, String)> {
    guard(|| {
        let prefs = parse_object(prefs_json, "prefs")?;
        let (chosen, chips) = settings_prefs::reminder_state(&prefs);
        Ok((chosen, dump(&Value::Array(chips))?))
    })
}

#[pyfunction]
fn settings_timer_state(prefs_json: &str, custom_open: bool) -> PyResult<String> {
    guard(|| {
        let prefs = parse_object(prefs_json, "prefs")?;
        dump(&settings_prefs::timer_state(&prefs, custom_open))
    })
}

#[pyfunction]
fn settings_round_to_grid(updates_json: &str, prefs_json: &str) -> PyResult<(bool, String)> {
    guard(|| {
        let mut updates = parse_object(updates_json, "updates")?;
        let prefs = parse_object(prefs_json, "prefs")?;
        let moved = settings_prefs::round_to_grid(&mut updates, &prefs);
        Ok((moved, dump(&Value::Object(updates))?))
    })
}

#[pyfunction]
fn settings_reminder_limits(limits_json: &str) -> PyResult<String> {
    guard(|| {
        let limits = parse_json(limits_json, "limits")?;
        Ok(settings_prefs::reminder_limits(&limits))
    })
}

#[pyfunction]
fn settings_school_block(repeats_json: &str) -> PyResult<String> {
    guard(|| {
        let repeats = parse_array_or_null(repeats_json, "repeats")?;
        let found = settings_prefs::school_block(&repeats).unwrap_or(Value::Null);
        dump(&found)
    })
}

#[pyfunction]
fn settings_this_week_line(
    blocks_json: &str,
    repeats_json: &str,
    saved_prefs_json: &str,
    week_start: Option<&str>,
) -> PyResult<String> {
    guard(|| {
        let blocks = parse_array_or_null(blocks_json, "blocks")?;
        let repeats = parse_array_or_null(repeats_json, "repeats")?;
        let saved_prefs = parse_object(saved_prefs_json, "prefs")?;
        Ok(settings_prefs::this_week_line_for_school(
            &blocks,
            &repeats,
            &saved_prefs,
            week_start.unwrap_or(""),
        ))
    })
}

#[pyfunction]
fn settings_save_school_hours_plan(
    school: &SchoolHoursHandle,
    repeats_json: &str,
) -> PyResult<String> {
    guard(|| {
        let repeats = parse_array_or_null(repeats_json, "repeats")?;
        let school_guard = school.locked()?;
        let plan =
            settings_prefs::save_school_hours_plan(&school_guard, &repeats).map_err(raise)?;
        dump(&plan)
    })
}

#[pyfunction]
fn settings_play_tone_plan(prefs_json: &str) -> PyResult<String> {
    guard(|| {
        let prefs = parse_object(prefs_json, "prefs")?;
        dump(&settings_prefs::play_tone_plan(&prefs))
    })
}

pub fn add(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add(
        "SETTINGS_NEW_WINDOW_JSON",
        dump(&settings_prefs::new_window_json())?,
    )?;
    module.add(
        "SETTINGS_NEW_PROTECTED_JSON",
        dump(&settings_prefs::new_protected_json())?,
    )?;
    module.add_class::<StudyHoursHandle>()?;
    module.add_class::<SchoolHoursHandle>()?;
    module.add_class::<SettingsPrefsHandle>()?;
    crate::export!(
        module,
        settings_grid_clock,
        settings_capabilities,
        settings_static_tables,
        settings_reminder_state,
        settings_timer_state,
        settings_round_to_grid,
        settings_reminder_limits,
        settings_school_block,
        settings_this_week_line,
        settings_save_school_hours_plan,
        settings_play_tone_plan,
    );
    Ok(())
}
