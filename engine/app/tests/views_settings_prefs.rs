//! Tests for Settings Part A (`flexweek_app::views::settings_prefs`): hours drafts, capability
//! resolution, reminder/timer projections, optimistic write settling, preference setters, School
//! hours save/delete plans, test-tone choice, and Jonathan's fast-edit rule (reading `_unsaved`
//! in `setTimerLength`, `setAutoSplit`, and `saveStudyHours`).

use std::sync::Mutex;

use flexweek_app::views::settings_prefs::{
    Capabilities, LEAD_MAX, SAVE_REFUSED, SPOTIFY_LINK_ERROR, SchoolHours, SettingsPrefsState,
    StudyHours, grid_clock, play_tone_plan, reminder_limits, reminder_state, round_to_grid,
    save_school_hours_plan, school_block, static_tables_json, this_week_line_for_school,
    timer_state,
};
use flexweek_engine::desk::weekmodel::set_clock_24h;
use serde_json::{Map, Value, json};

static CLOCK_LOCK: Mutex<()> = Mutex::new(());

fn with_clock<R>(h24: bool, f: impl FnOnce() -> R) -> R {
    let _guard = CLOCK_LOCK.lock().unwrap_or_else(|e| e.into_inner());
    set_clock_24h(h24);
    let out = f();
    set_clock_24h(true);
    out
}

fn map(value: Value) -> Map<String, Value> {
    value.as_object().cloned().expect("expected JSON object")
}

// --- bridge_hours rules ---

#[test]
fn typed_times_land_on_the_fifteen_minute_grid() {
    assert_eq!(grid_clock("4 pm", false).as_deref(), Some("16:00"));
    assert_eq!(grid_clock("16:07", false).as_deref(), Some("16:00"));
    assert_eq!(grid_clock("16:29", false).as_deref(), Some("16:15"));
    assert_eq!(grid_clock("8:30", false).as_deref(), Some("08:30"));
    assert_eq!(grid_clock("not a time", false), None);
}

#[test]
fn end_of_day_is_24_00_and_start_is_refused() {
    assert_eq!(grid_clock("24:00", true).as_deref(), Some("24:00"));
    let mut study = StudyHours::new();
    study.add_window(None).unwrap();
    study.set_time("windows", 0, "start", "24:00");
    assert_eq!(study.error, "Type a time such as 4 pm or 16:00.");
    assert_eq!(study.windows[0].start, "16:00");
    study.set_time("windows", 0, "end", "24:00");
    assert_eq!(study.error, "");
    assert_eq!(study.windows[0].end, "24:00");
}

#[test]
fn saved_study_hours_round_trip() {
    let saved = json!({
        "work_windows": [{"days": [0, 2], "start": "15:30", "end": "18:00", "subject": "Maths"}],
        "protected": [{"days": [1], "kind": "meal", "start": "12:00", "duration_min": 45, "title": "Lunch"}],
    });
    let mut study = StudyHours::new();
    study.load(&saved).unwrap();
    assert!(!study.dirty);
    assert_eq!(Value::Array(study.saved_windows()), saved["work_windows"]);
    assert_eq!(
        Value::Array(study.saved_protected().unwrap()),
        saved["protected"]
    );
}

#[test]
fn study_end_not_after_start_refused_in_dialog_words() {
    with_clock(false, || {
        let mut study = StudyHours::new();
        study
            .add_window(Some(
                &json!({"days": [0], "start": "15:30", "end": "18:00"}),
            ))
            .unwrap();
        study.set_time("windows", 0, "end", "3 pm");
        assert_eq!(
            study.problem().unwrap(),
            "End needs to be later than Start (3:30 PM)."
        );
    });
}

#[test]
fn protected_times_may_not_overlap_on_shared_day() {
    let mut study = StudyHours::new();
    study.add_protected();
    study.add_protected();
    study.set_time("protected", 0, "start", "5 pm");
    study.set_time("protected", 0, "end", "6 pm");
    study.set_time("protected", 1, "start", "5:30 pm");
    study.set_time("protected", 1, "end", "6:30 pm");
    assert_eq!(
        study.problem().unwrap(),
        "That overlaps another protected time on Monday."
    );
    for day in 0..5 {
        study.toggle_day("protected", 1, day);
    }
    study.toggle_day("protected", 1, 5);
    assert_eq!(study.protected_rows[1].days, vec![5]);
    assert_eq!(study.problem().unwrap(), "");
}

#[test]
fn study_row_with_no_day_is_refused() {
    let mut study = StudyHours::new();
    study
        .add_window(Some(
            &json!({"days": [3], "start": "16:00", "end": "17:00"}),
        ))
        .unwrap();
    study.toggle_day("windows", 0, 3);
    assert_eq!(study.problem().unwrap(), "Pick at least one day.");
}

#[test]
fn study_and_protected_enforce_21_item_cap() {
    let mut study = StudyHours::new();
    for _ in 0..21 {
        study.add_window(None).unwrap();
    }
    assert_eq!(study.windows.len(), 21);
    assert_eq!(study.error, "");
    study.add_window(None).unwrap();
    assert_eq!(study.windows.len(), 21);
    assert_eq!(study.error, "Up to 21 sets of study hours.");

    let mut study2 = StudyHours::new();
    for _ in 0..21 {
        study2.add_protected();
    }
    study2.add_protected();
    assert_eq!(study2.protected_rows.len(), 21);
    assert_eq!(study2.error, "Up to 21 protected times.");
}

#[test]
fn study_text_trims_to_40_chars_and_kind_validates() {
    let mut study = StudyHours::new();
    study.add_window(None).unwrap();
    let long = format!("  {}  ", "a".repeat(55));
    study.set_text("windows", 0, "subject", &long);
    assert_eq!(study.windows[0].subject.chars().count(), 40);

    study.add_protected();
    study.set_kind(0, "meal");
    assert_eq!(study.protected_rows[0].kind, "meal");
    study.set_kind(0, "bogus");
    assert_eq!(study.protected_rows[0].kind, "meal");
    study.remove("windows", 0);
    assert!(study.windows.is_empty());
}

#[test]
fn school_hours_defaults_load_and_validation() {
    with_clock(false, || {
        let fresh = SchoolHours::new();
        let mut loaded = SchoolHours::new();
        loaded.load(None).unwrap();
        for hours in [&fresh, &loaded] {
            assert_eq!(hours.days, vec![0, 1, 2, 3, 4]);
            assert_eq!(hours.start, "08:00");
            assert_eq!(hours.end, "15:00");
            assert_eq!(hours.minutes().unwrap(), 420);
        }

        let mut school = SchoolHours::new();
        school
            .load(Some(
                &json!({"id": "school", "days": [0, 1], "start": "09:00", "duration_min": 300}),
            ))
            .unwrap();
        assert!(school.exists);
        assert_eq!(school.end, "14:00");
        school.set_time("end", "8 am");
        assert_eq!(
            school.problem().unwrap(),
            "End needs to be later than Start (9:00 AM)."
        );

        let mut empty = SchoolHours::new();
        empty
            .load(Some(
                &json!({"id": "school", "days": [2], "start": "09:00", "duration_min": 300}),
            ))
            .unwrap();
        empty.toggle_day(2);
        assert!(empty.days.is_empty());
        assert_eq!(empty.problem().unwrap(), "");
    });
}

// --- Capabilities, reminder/timer projections, limits ---

#[test]
fn capability_resolution_picks_first_matching_name() {
    let caps = Capabilities::resolve(&[
        "weekends_homework_free",
        "smart_buffer_min",
        "prioritize_urgent",
        "split_long_tasks",
        "show_weekends",
    ]);
    assert_eq!(caps.weekend_free.as_deref(), Some("weekends_homework_free"));
    assert_eq!(caps.buffer.as_deref(), Some("smart_buffer_min"));
    assert_eq!(caps.urgent.as_deref(), Some("prioritize_urgent"));
    assert_eq!(caps.split.as_deref(), Some("split_long_tasks"));
    assert_eq!(caps.show_weekends.as_deref(), Some("show_weekends"));

    let empty = Capabilities::resolve(&[]);
    assert_eq!(empty.weekend_free, None);
    assert_eq!(empty.buffer, None);
    assert_eq!(empty.urgent, None);
    assert_eq!(empty.split, None);
    assert_eq!(empty.show_weekends, None);
}

#[test]
fn reminder_state_preserves_unusual_saved_lead_and_off() {
    let (chosen, chips) = reminder_state(&map(
        json!({"reminders_enabled": true, "reminder_lead_min": 17}),
    ));
    assert_eq!(chosen, "17");
    assert_eq!(chips.len(), 5);
    assert_eq!(chips[4], json!({"label": "17m", "value": "17"}));

    let (off_chosen, off_chips) = reminder_state(&map(
        json!({"reminders_enabled": false, "reminder_lead_min": 17}),
    ));
    assert_eq!(off_chosen, "off");
    assert_eq!(off_chips.len(), 4);

    let (ten_chosen, ten_chips) = reminder_state(&map(json!({"reminder_lead_min": 10})));
    assert_eq!(ten_chosen, "10");
    assert_eq!(ten_chips.len(), 4);

    let (oob_chosen, oob_chips) = reminder_state(&map(json!({"reminder_lead_min": 121})));
    assert_eq!(oob_chosen, "");
    assert_eq!(oob_chips.len(), 4);
}

#[test]
fn timer_state_matches_presets_custom_and_split_step() {
    let std_view = timer_state(&map(json!({})), false);
    assert_eq!(std_view["timerPreset"], "standard");
    assert_eq!(std_view["timerWork"], 30);
    assert_eq!(std_view["timerBreak"], 15);
    assert_eq!(std_view["timerLong"], 30);
    assert_eq!(std_view["timerEvery"], 4);
    assert_eq!(std_view["timerStep"], 1);
    assert_eq!(std_view["timerFrom"], 1);

    let open_custom = timer_state(&map(json!({})), true);
    assert_eq!(open_custom["timerPreset"], "custom");

    let custom_25_5 = timer_state(
        &map(json!({"timer_work_min": 25, "timer_break_min": 5, "auto_split_pomodoro": true})),
        false,
    );
    assert_eq!(custom_25_5["timerPreset"], "custom");
    assert_eq!(custom_25_5["timerStep"], 15);
    assert_eq!(custom_25_5["timerFrom"], 15);
}

#[test]
fn reminder_limits_joins_spotify_and_duplicate_only() {
    let text = reminder_limits(&json!({
        "spotify": "A Spotify link is best-effort.",
        "duplicate": "The same block start fires at most one reminder until it is handled.",
        "web_open": "not shown on the desktop",
    }));
    assert_eq!(
        text,
        "A Spotify link is best-effort. The same block start fires at most one reminder until it is handled."
    );
    assert_eq!(reminder_limits(&json!({})), "");
    assert_eq!(reminder_limits(&Value::Null), "");
}

// --- Optimistic write state machine ---

#[test]
fn optimistic_write_keeps_newer_value_and_preserves_failure_notice_on_sibling_success() {
    let mut state = SettingsPrefsState::new();
    let u1 = map(json!({"reminder_sound": false}));
    let seq1 = state.begin_write(&u1);
    let u2 = map(json!({"end_chime": true}));
    let seq2 = state.begin_write(&u2);

    let eff = state.effective_prefs(&map(json!({"reminder_sound": true, "end_chime": false})));
    assert_eq!(eff["reminder_sound"], false);
    assert_eq!(eff["end_chime"], true);

    // First write fails: records failed_at = current write_seq (seq2) and sets notice.
    let res1 = state.finish_write(seq1, &u1, false, None);
    assert_eq!(res1["notice"], SAVE_REFUSED);
    assert_eq!(res1["refresh"], false);
    assert!(!state.unsaved.contains_key("reminder_sound"));
    assert_eq!(state.unsaved["end_chime"], true);

    // Already-queued sibling write succeeds: seq2 <= failed_at, so failure notice stays (notice = null).
    let res2 = state.finish_write(seq2, &u2, true, None);
    assert_eq!(res2["refresh"], true);
    assert_eq!(res2["notice"], Value::Null);
    assert!(state.unsaved.is_empty());

    // A later write after the failure succeeds: seq3 > failed_at, so notice clears ("").
    let u3 = map(json!({"tray_notifications": false}));
    let seq3 = state.begin_write(&u3);
    let res3 = state.finish_write(seq3, &u3, true, Some(true));
    assert_eq!(res3["notice"], "");
    assert_eq!(res3["applyLogin"], true);
}

#[test]
fn settling_older_write_does_not_erase_newer_write_for_same_key() {
    let mut state = SettingsPrefsState::new();
    let u1 = map(json!({"alert_volume": 30}));
    let seq1 = state.begin_write(&u1);
    let u2 = map(json!({"alert_volume": 70}));
    let _seq2 = state.begin_write(&u2);

    state.finish_write(seq1, &u1, true, None);
    assert_eq!(state.unsaved["alert_volume"], 70);
}

#[test]
fn rejected_dispatch_settles_and_marks_failure() {
    let mut state = SettingsPrefsState::new();
    let u1 = map(json!({"clock_24h": true}));
    let _seq = state.begin_write(&u1);
    let notice = state.after_dispatch(false, &u1);
    assert_eq!(notice, Some(SAVE_REFUSED));
    assert!(state.unsaved.is_empty());
    assert_eq!(state.failed_at, state.write_seq);
}

// --- Preference setters validation ---

#[test]
fn preference_setters_validate_ranges_and_values() {
    let mut state = SettingsPrefsState::new();
    let caps = Capabilities::from_default_fields();

    assert_eq!(state.set_clock(true)["updates"], json!({"clock_24h": true}));
    assert_eq!(
        state.set_focus_audio("rain")["updates"],
        json!({"focus_audio": "rain"})
    );
    assert_eq!(state.set_focus_audio("bogus")["kind"], "noop");

    let bad_spot = state.set_spotify("https://example.com/not-spotify");
    assert_eq!(bad_spot["kind"], "publish");
    assert_eq!(state.spotify_error, SPOTIFY_LINK_ERROR);
    let good_spot =
        state.set_spotify("  https://open.spotify.com/playlist/37i9dQZF1DX8Uebhn9wzrS  ");
    assert_eq!(good_spot["kind"], "write");
    assert_eq!(state.spotify_error, "");
    assert_eq!(
        good_spot["updates"],
        json!({"default_spotify_url": "https://open.spotify.com/playlist/37i9dQZF1DX8Uebhn9wzrS"})
    );
    let clear_spot = state.set_spotify("   ");
    assert_eq!(
        clear_spot["updates"],
        json!({"default_spotify_url": Value::Null})
    );

    assert_eq!(
        state.set_reminder("off")["updates"],
        json!({"reminders_enabled": false})
    );
    assert_eq!(
        state.set_reminder("10")["updates"],
        json!({"reminders_enabled": true, "reminder_lead_min": 10})
    );
    assert_eq!(state.set_reminder("20")["kind"], "noop");

    assert_eq!(
        state.set_reminder_lead(Some(0))["updates"],
        json!({"reminder_lead_min": 0})
    );
    assert_eq!(
        state.set_reminder_lead(Some(LEAD_MAX))["updates"],
        json!({"reminder_lead_min": 120})
    );
    assert_eq!(state.set_reminder_lead(Some(-1))["notice"], SAVE_REFUSED);
    assert_eq!(state.set_reminder_lead(Some(121))["notice"], SAVE_REFUSED);
    assert_eq!(state.set_reminder_lead(None)["notice"], SAVE_REFUSED);

    assert_eq!(
        state.set_volume(Some(35))["updates"],
        json!({"alert_volume": 35})
    );
    assert_eq!(state.set_volume(Some(-1))["notice"], SAVE_REFUSED);
    assert_eq!(state.set_volume(Some(101))["notice"], SAVE_REFUSED);
    assert_eq!(state.set_volume(None)["notice"], SAVE_REFUSED);

    assert_eq!(
        state.set_tone("glass")["updates"],
        json!({"alarm_tone": "glass"})
    );
    assert_eq!(state.set_tone("airhorn")["kind"], "noop");

    assert_eq!(state.set_accent("sea")["updates"], json!({"accent": "sea"}));
    assert_eq!(state.set_accent("neon")["kind"], "noop");
    assert_eq!(state.set_font("serif")["kind"], "font");
    assert_eq!(state.set_font("comic")["kind"], "noop");

    assert_eq!(
        state.set_cutoff("21:00")["updates"],
        json!({"day_cutoff": "21:00"})
    );
    assert_eq!(
        state.set_cutoff("")["updates"],
        json!({"day_cutoff": Value::Null})
    );
    assert_eq!(state.set_cutoff("19:00")["kind"], "noop");

    assert_eq!(
        state.set_buffer(15, &caps)["updates"],
        json!({"buffer_min": 15})
    );
    assert_eq!(state.set_buffer(20, &caps)["kind"], "noop");

    assert_eq!(state.set_week_start("wednesday")["kind"], "week_start");
    assert_eq!(state.set_week_start("someday")["kind"], "noop");

    assert_eq!(
        state.set_drag_step(5)["updates"],
        json!({"drag_step_min": 5})
    );
    assert_eq!(state.set_drag_step(10)["kind"], "noop");

    assert_eq!(
        state.set_animations("extra")["updates"],
        json!({"motion": "extra"})
    );
    assert_eq!(state.set_animations("fast")["kind"], "noop");

    assert_eq!(
        state.set_open_on("myday")["updates"],
        json!({"preferred_view": "myday"})
    );
    assert_eq!(state.set_open_on("settings")["kind"], "noop");

    assert_eq!(
        state.set_planning_style("manual")["updates"],
        json!({"planning_style": "manual"})
    );
    assert_eq!(state.set_planning_style("sometimes")["kind"], "noop");

    let login = state.set_start_at_login(true);
    assert_eq!(login["updates"], json!({"start_at_login": true}));
    assert_eq!(login["login"], true);
}

#[test]
fn timer_preset_and_auto_split_rounding() {
    let mut state = SettingsPrefsState::new();
    let short = state.set_timer_preset("short");
    assert_eq!(
        short["updates"],
        json!({
            "timer_work_min": 15,
            "timer_break_min": 15,
            "timer_long_break_min": 30,
            "timer_long_break_every": 4,
        })
    );
    assert!(!state.timer_custom);

    let custom = state.set_timer_preset("custom");
    assert_eq!(custom["kind"], "publish");
    assert!(state.timer_custom);

    let saved = map(json!({"timer_work_min": 44, "timer_break_min": 14}));
    let split = state.set_auto_split(true, &saved);
    assert_eq!(
        split["updates"],
        json!({"auto_split_pomodoro": true, "timer_work_min": 45, "timer_break_min": 15})
    );
    assert_eq!(
        state.timer_note,
        "Focus lengths were rounded to 15 minutes so FlexWeek can split them into sessions and breaks."
    );

    let mut updates = map(json!({}));
    assert!(round_to_grid(&mut updates, &saved));
    assert_eq!(updates["timer_work_min"], 45);
    assert_eq!(updates["timer_break_min"], 15);
}

// --- Jonathan's 2026-11-28 behaviour change: fast edits read `_unsaved` ---

#[test]
fn fast_timer_length_then_auto_split_uses_unsaved_length_instead_of_stale_saved() {
    let mut state = SettingsPrefsState::new();
    let saved = map(json!({
        "timer_work_min": 30,
        "timer_break_min": 15,
        "timer_long_break_min": 30,
        "timer_long_break_every": 4,
        "auto_split_pomodoro": false,
    }));

    // User sets custom work length to 44 (in-flight in `_unsaved`; server still holds 30).
    let first = state.set_timer_length("work", Some(44), &saved);
    let first_updates = map(first["updates"].clone());
    assert_eq!(first_updates["timer_work_min"], 44);
    state.begin_write(&first_updates);

    // Immediately flips "Split long homework" ON before first save completes.
    // Must round the unsaved 44 -> 45 and show the rounding note (not ignore 44 by reading stale 30).
    let second = state.set_auto_split(true, &saved);
    assert_eq!(second["updates"]["auto_split_pomodoro"], true);
    assert_eq!(second["updates"]["timer_work_min"], 45);
    assert_eq!(
        state.timer_note,
        "Focus lengths were rounded to 15 minutes so FlexWeek can split them into sessions and breaks."
    );

    // Reverse scenario: saved had off-grid 44, user just changed it to on-grid 60 (in-flight).
    // Flipping auto-split ON must NOT overwrite 60 with 45 from stale saved 44.
    let mut state2 = SettingsPrefsState::new();
    let saved2 = map(json!({"timer_work_min": 44, "auto_split_pomodoro": false}));
    let to_60 = state2.set_timer_length("work", Some(60), &saved2);
    state2.begin_write(&map(to_60["updates"].clone()));
    let split2 = state2.set_auto_split(true, &saved2);
    assert_eq!(split2["updates"], json!({"auto_split_pomodoro": true}));
    assert_eq!(state2.timer_note, "");
}

#[test]
fn fast_auto_split_then_timer_length_uses_unsaved_auto_split() {
    let mut state = SettingsPrefsState::new();
    let saved = map(json!({"auto_split_pomodoro": false, "timer_work_min": 30}));

    // Flip auto-split ON (in-flight in `_unsaved`; server still holds false).
    let first = state.set_auto_split(true, &saved);
    state.begin_write(&map(first["updates"].clone()));

    // Immediately try to set an off-grid length 40: must be refused because unsaved auto_split is true.
    let refused = state.set_timer_length("work", Some(40), &saved);
    assert_eq!(refused["kind"], "publish");
    assert_eq!(refused["notice"], SAVE_REFUSED);

    // Reverse: saved has auto_split=true, user turns it OFF (in-flight), then sets 40 -> accepted!
    let mut state2 = SettingsPrefsState::new();
    let saved2 = map(json!({"auto_split_pomodoro": true, "timer_work_min": 45}));
    let off = state2.set_auto_split(false, &saved2);
    state2.begin_write(&map(off["updates"].clone()));
    let accepted = state2.set_timer_length("work", Some(40), &saved2);
    assert_eq!(accepted["kind"], "write");
    assert_eq!(accepted["updates"], json!({"timer_work_min": 40}));
}

#[test]
fn fast_cutoff_change_then_save_study_hours_keeps_unsaved_cutoff() {
    let mut state = SettingsPrefsState::new();
    let saved = map(json!({"day_cutoff": "20:00"}));

    // User changes cutoff to 21:30 (in-flight in `_unsaved`; server still holds 20:00).
    let cut = state.set_cutoff("21:30");
    state.begin_write(&map(cut["updates"].clone()));

    let mut study = StudyHours::new();
    study.add_window(None).unwrap();
    let plan = state.prepare_save_study_hours(&mut study, &saved).unwrap();
    assert_eq!(plan["kind"], "save");
    assert_eq!(plan["cutoff"], "21:30");

    // Clearing cutoff ("") in-flight must send null, not stale "20:00".
    let clear = state.set_cutoff("");
    state.begin_write(&map(clear["updates"].clone()));
    let plan_cleared = state.prepare_save_study_hours(&mut study, &saved).unwrap();
    assert_eq!(plan_cleared["kind"], "save");
    assert_eq!(plan_cleared["cutoff"], Value::Null);
}

// --- School hours save/delete plan ---

#[test]
fn save_school_hours_builds_add_edit_delete_and_error_plans() {
    with_clock(false, || {
        let mut school = SchoolHours::new();
        school.set_time("start", "9 am");
        school.set_time("end", "3 pm");
        school.toggle_day(4);

        // Adding School when no repeat exists prepends it.
        let existing = vec![
            json!({"id": "soccer", "kind": "locked", "title": "Soccer", "days": [2], "start": "16:00", "duration_min": 60}),
        ];
        let add_plan = save_school_hours_plan(&school, &existing).unwrap();
        assert_eq!(add_plan["kind"], "save");
        assert_eq!(add_plan["label"], "editing School hours");
        assert_eq!(
            add_plan["notice"],
            "School now 9:00 AM\u{2013}3:00 PM every week"
        );
        assert_eq!(add_plan["repeats"].as_array().unwrap().len(), 2);
        assert_eq!(add_plan["repeats"][0]["id"], "school");
        assert_eq!(add_plan["repeats"][0]["days"], json!([0, 1, 2, 3]));
        assert_eq!(add_plan["repeats"][0]["duration_min"], 360);

        // Editing existing School replaces it in place.
        let with_school = vec![
            existing[0].clone(),
            json!({"id": "school", "kind": "locked", "title": "School", "category": "class", "days": [0, 1, 2, 3, 4], "start": "08:00", "duration_min": 420}),
        ];
        let edit_plan = save_school_hours_plan(&school, &with_school).unwrap();
        assert_eq!(edit_plan["kind"], "save");
        assert_eq!(edit_plan["repeats"][0]["id"], "soccer");
        assert_eq!(edit_plan["repeats"][1]["id"], "school");
        assert_eq!(edit_plan["repeats"][1]["start"], "09:00");

        // Deleting School when all days unticked.
        let mut empty_school = SchoolHours::new();
        empty_school.days.clear();
        let del_plan = save_school_hours_plan(&empty_school, &with_school).unwrap();
        assert_eq!(del_plan["kind"], "delete");
        assert_eq!(del_plan["label"], "deleting School");
        assert_eq!(
            del_plan["notice"],
            "Deleted School from this week and every week after."
        );
        assert_eq!(del_plan["repeats"].as_array().unwrap().len(), 1);
        assert_eq!(del_plan["repeats"][0]["id"], "soccer");

        // Unticking all days when no School repeat exists is a clean no-op.
        let noop_plan = save_school_hours_plan(&empty_school, &existing).unwrap();
        assert_eq!(noop_plan["kind"], "noop_clean");

        // End before start returns error.
        let mut bad_school = SchoolHours::new();
        bad_school.set_time("end", "7 am");
        let err_plan = save_school_hours_plan(&bad_school, &existing).unwrap();
        assert_eq!(err_plan["kind"], "error");
        assert_eq!(
            err_plan["error"],
            "End needs to be later than Start (8:00 AM)."
        );
    });
}

// --- playTone sound choice ---

#[test]
fn play_tone_plan_picks_tone_spotify_and_volume() {
    let low = play_tone_plan(&map(json!({"alarm_tone": "low", "alert_volume": 40})));
    assert_eq!(low["spotifyLink"], Value::Null);
    assert_eq!(low["bellTone"], "low");
    assert_eq!(low["volume"], 40);

    let spot_no_link = play_tone_plan(&map(json!({"alarm_tone": "spotify"})));
    assert_eq!(spot_no_link["spotifyLink"], Value::Null);
    assert_eq!(spot_no_link["bellTone"], "chime");
    assert_eq!(spot_no_link["volume"], 80);

    let spot_with_link = play_tone_plan(&map(json!({
        "alarm_tone": "spotify",
        "default_spotify_url": "https://open.spotify.com/track/abc",
        "alert_volume": 0,
    })));
    assert_eq!(
        spot_with_link["spotifyLink"],
        "https://open.spotify.com/track/abc"
    );
    assert_eq!(spot_with_link["bellTone"], "chime");
    assert_eq!(spot_with_link["volume"], 0);
}

#[test]
fn build_prefs_state_projects_custom_cutoff_and_school_block_helpers() {
    with_clock(true, || {
        let state = SettingsPrefsState::new();
        let mut study = StudyHours::new();
        let mut school = SchoolHours::new();
        let caps = Capabilities::from_default_fields();
        let saved = map(json!({
            "day_cutoff": "19:30",
            "buffer_min": 0,
            "drag_step_min": 5,
            "motion": "reduce",
            "preferred_view": "day",
            "planning_style": "auto",
            "alarm_tone": "spotify",
        }));
        let view = state
            .build_prefs_state(
                &saved,
                &mut study,
                &mut school,
                None,
                &caps,
                "wednesday",
                "",
                &json!({}),
                "2.0.0",
                "dev",
            )
            .unwrap();
        assert_eq!(view["cutoff"], "19:30");
        assert_eq!(
            view["cutoffChoices"][0],
            json!({"label": "No limit", "value": ""})
        );
        assert_eq!(
            view["cutoffChoices"][1],
            json!({"label": "19:30", "value": "19:30"})
        );
        assert_eq!(view["buffer"], 0);
        assert_eq!(view["dragStep"], 5);
        assert_eq!(view["reduceMotion"], true);
        assert_eq!(view["animations"], "reduce");
        assert_eq!(view["openOn"], "day");
        assert_eq!(view["planningStyle"], "auto");
        assert_eq!(view["toneNote"], true);
        assert_eq!(view["version"], "FlexWeek 2.0.0 (developer build)");
        assert_eq!(view["weekStart"], "wednesday");
        assert_eq!(view["showClock"], true);
        assert_eq!(view["showSplit"], true);

        let repeats =
            vec![json!({"id": "school", "days": [0, 1], "start": "08:00", "duration_min": 360})];
        assert!(school_block(&repeats).is_some());
        assert_eq!(
            this_week_line_for_school(&[], &[], &saved, "2026-11-23"),
            ""
        );
        assert!(static_tables_json()["cutoffs"].is_array());
    });
}
