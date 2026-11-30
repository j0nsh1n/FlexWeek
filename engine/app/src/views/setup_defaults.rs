//! What a new account's Setup starts with (audit J34). Anytime saves no study hours, so the planner
//! treated the whole evening as open and put homework at 10:30 PM. A new account now begins with a
//! "no homework after" time, whichever study-hours card it picks. Accounts that already exist keep
//! what they have, and a time chosen in Setup replaces this one.

use serde_json::{Map, Value, json};

/// The time new accounts stop homework at, in the planner's own HH:MM form.
pub const NEW_ACCOUNT_CUTOFF: &str = "22:00";

/// Said under the study-hours cards while the cutoff is the default one.
pub const CUTOFF_NOTE: &str =
    "Homework is planned no later than 10:00 PM. You can change this in Settings.";

fn saved_cutoff(prefs: Option<&Value>) -> Option<&str> {
    prefs?
        .get("day_cutoff")?
        .as_str()
        .filter(|text| !text.is_empty())
}

/// The preference changes to queue when Setup opens: the default cutoff for a new account that has none.
pub fn new_account_updates(prefs: Option<&Value>, new_account: bool) -> Map<String, Value> {
    let mut updates = Map::new();
    if new_account && saved_cutoff(prefs).is_none() {
        updates.insert("day_cutoff".into(), json!(NEW_ACCOUNT_CUTOFF));
    }
    updates
}

/// The cutoff the School hours page opens on: the saved one, else the default for a new account.
pub fn starting_cutoff(saved: Option<&str>, new_account: bool) -> String {
    match saved.filter(|text| !text.is_empty()) {
        Some(text) => text.to_string(),
        None if new_account => NEW_ACCOUNT_CUTOFF.to_string(),
        None => String::new(),
    }
}

/// The line under the study-hours cards: only on that step, and only while it is true of the cutoff now picked.
pub fn cutoff_note(cutoff: &str, on_study_step: bool) -> &'static str {
    if on_study_step && cutoff == NEW_ACCOUNT_CUTOFF {
        CUTOFF_NOTE
    } else {
        ""
    }
}

/// Whether a saved cutoff is the student's own pick, which opens the Custom card. The default a new
/// account is given is not one.
pub fn cutoff_is_custom(saved: Option<&str>) -> bool {
    saved.is_some_and(|text| !text.is_empty() && text != NEW_ACCOUNT_CUTOFF)
}
