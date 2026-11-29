//! A new account's Setup starts with "no homework after 10:00 PM" (audit J34), so Anytime no longer lets
//! Plan or Place now put homework late at night. Expected values come from Jonathan's pick of 2026-11-28:
//! "Any time, but stop at 10 PM."

use flexweek_app::views::setup_defaults::{
    CUTOFF_NOTE, cutoff_is_custom, cutoff_note, new_account_updates, starting_cutoff,
};
use flexweek_service::plans::{Stopwatch, plan};
use flexweek_service::preferences::{read_preferences, write_preferences};
use flexweek_testkit::TestDb;
use serde_json::{Value, json};

const SATURDAY: i64 = 5;
const NINE_THIRTY_PM: i64 = 21 * 60 + 30;

fn solve(db: &TestDb, user: i64, block: Value) -> Value {
    let start_clock = || -> Stopwatch { Box::new(|| 0.0) };
    plan(
        &db.path,
        user,
        &json!({ "blocks": [block], "now_floor": [SATURDAY, NINE_THIRTY_PM] }),
        &start_clock,
    )
    .unwrap()
}

/// Homework with no hours of its own to stay in: what an Anytime account has.
fn homework(minutes: i64, earliest_first: bool) -> Value {
    json!({ "id": "hw", "title": "Homework", "kind": "flexible", "duration_min": minutes,
            "days": [SATURDAY], "priority": 3, "energy": "medium", "prefer_earliest": earliest_first })
}

fn placed(trace: &Value) -> Vec<Value> {
    trace["placed"].as_array().cloned().unwrap_or_default()
}

fn minutes_of(start: &Value) -> i64 {
    let text = start.as_str().unwrap();
    let (hours, minutes) = text.split_once(':').unwrap();
    hours.parse::<i64>().unwrap() * 60 + minutes.parse::<i64>().unwrap()
}

/// A fresh account as Setup leaves it after the Anytime card: no study hours, and whatever updates the
/// new-account rule queued on top.
fn fresh_anytime_account(db: &TestDb, name: &str, new_account: bool) -> i64 {
    let user = db.account(name);
    let mut prefs = read_preferences(&db.path, user).unwrap();
    assert!(
        prefs["day_cutoff"].is_null(),
        "a fresh account has no cutoff of its own"
    );
    for (key, value) in new_account_updates(Some(&prefs), new_account) {
        prefs[key] = value;
    }
    write_preferences(&db.path, user, &prefs).unwrap();
    user
}

#[test]
fn a_fresh_anytime_account_gets_ten_pm() {
    let db = TestDb::new("setup-defaults-anytime");
    let user = fresh_anytime_account(&db, "ana", true);
    assert_eq!(
        read_preferences(&db.path, user).unwrap()["day_cutoff"],
        "22:00"
    );
}

#[test]
fn a_fresh_after_school_account_gets_ten_pm_too() {
    let db = TestDb::new("setup-defaults-after-school");
    let user = db.account("ben");
    let mut prefs = read_preferences(&db.path, user).unwrap();
    prefs["work_windows"] = json!([{ "days": [0, 1, 2, 3, 4], "start": "15:30", "end": "18:00" }]);
    let updates = new_account_updates(Some(&prefs), true);
    assert_eq!(updates.get("day_cutoff"), Some(&json!("22:00")));
}

#[test]
fn an_existing_account_without_a_cutoff_keeps_none() {
    let prefs = json!({ "day_cutoff": null });
    assert!(new_account_updates(Some(&prefs), false).is_empty());
    assert!(new_account_updates(None, false).is_empty());
    assert_eq!(starting_cutoff(None, false), "");
    assert_eq!(starting_cutoff(Some(""), false), "");
}

#[test]
fn a_cutoff_chosen_in_setup_wins() {
    let prefs = json!({ "day_cutoff": "21:00" });
    assert!(new_account_updates(Some(&prefs), true).is_empty());
    assert_eq!(starting_cutoff(Some("21:00"), true), "21:00");
}

#[test]
fn setup_names_the_default_only_while_it_is_the_cutoff() {
    assert_eq!(
        CUTOFF_NOTE,
        "Homework is planned no later than 10:00 PM. You can change this in Settings."
    );
    assert_eq!(cutoff_note("22:00", true), CUTOFF_NOTE);
    assert_eq!(cutoff_note("21:00", true), "");
    assert_eq!(cutoff_note("", true), "");
    assert_eq!(cutoff_note("22:00", false), "");
}

#[test]
fn plan_puts_nothing_after_ten_pm_on_a_fresh_account() {
    let db = TestDb::new("setup-defaults-plan");
    let user = fresh_anytime_account(&db, "cam", true);
    let trace = solve(&db, user, homework(60, false));
    assert!(
        placed(&trace)
            .iter()
            .all(|block| minutes_of(&block["start"]) + 60 <= 22 * 60),
        "{trace}"
    );
    let short = solve(&db, user, homework(30, false));
    let rows = placed(&short);
    assert_eq!(rows.len(), 1, "{short}");
    assert_eq!(rows[0]["start"], "21:30");
}

#[test]
fn place_now_puts_nothing_after_ten_pm_on_a_fresh_account() {
    let db = TestDb::new("setup-defaults-place-now");
    let user = fresh_anytime_account(&db, "dee", true);
    let trace = solve(&db, user, homework(60, true));
    assert!(
        placed(&trace)
            .iter()
            .all(|block| minutes_of(&block["start"]) + 60 <= 22 * 60),
        "{trace}"
    );
}

/// The probe must be able to come back with the late block: without the default, the same homework lands
/// after 10 PM, which is the bug the student saw.
#[test]
fn without_the_default_the_same_homework_lands_after_ten_pm() {
    let db = TestDb::new("setup-defaults-control");
    let user = fresh_anytime_account(&db, "eli", false);
    let trace = solve(&db, user, homework(60, true));
    let rows = placed(&trace);
    assert_eq!(rows.len(), 1, "{trace}");
    assert!(minutes_of(&rows[0]["start"]) + 60 > 22 * 60, "{trace}");
}

/// "Run setup again" and a resumed first step read the saved cutoff: the default is not a choice, so it
/// must not open the Custom card (audit J34 review, finding 1).
#[test]
fn the_saved_default_cutoff_is_not_a_custom_choice() {
    assert!(!cutoff_is_custom(Some("22:00")));
    assert!(!cutoff_is_custom(None));
    assert!(!cutoff_is_custom(Some("")));
}

#[test]
fn any_other_saved_cutoff_is_a_custom_choice() {
    assert!(cutoff_is_custom(Some("21:00")));
    assert!(cutoff_is_custom(Some("23:00")));
    assert!(cutoff_is_custom(Some("22:15")));
}
