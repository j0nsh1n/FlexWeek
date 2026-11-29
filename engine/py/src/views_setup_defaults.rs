//! Python bindings for Setup's new-account defaults (`flexweek_app::views::setup_defaults`).
//! Every exported function body runs inside `guard(`.

use flexweek_app::views::setup_defaults;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use serde_json::Value;

use crate::guard;

#[pyfunction]
fn setup_new_account_updates_json(prefs_json: &str, new_account: bool) -> PyResult<String> {
    guard(|| {
        let prefs: Value = serde_json::from_str(prefs_json)
            .map_err(|error| PyValueError::new_err(format!("prefs_json: {error}")))?;
        let updates = setup_defaults::new_account_updates(Some(&prefs), new_account);
        Ok(Value::Object(updates).to_string())
    })
}

#[pyfunction]
#[pyo3(signature = (saved, new_account))]
fn setup_starting_cutoff(saved: Option<&str>, new_account: bool) -> PyResult<String> {
    guard(|| Ok(setup_defaults::starting_cutoff(saved, new_account)))
}

#[pyfunction]
fn setup_cutoff_note(cutoff: &str, on_study_step: bool) -> PyResult<&'static str> {
    guard(|| Ok(setup_defaults::cutoff_note(cutoff, on_study_step)))
}

#[pyfunction]
#[pyo3(signature = (saved))]
fn setup_cutoff_is_custom(saved: Option<&str>) -> PyResult<bool> {
    guard(|| Ok(setup_defaults::cutoff_is_custom(saved)))
}

pub fn add(module: &Bound<'_, PyModule>) -> PyResult<()> {
    crate::export!(
        module,
        setup_new_account_updates_json,
        setup_starting_cutoff,
        setup_cutoff_note,
        setup_cutoff_is_custom,
    );
    Ok(())
}
