//! Place now's next-week request and commit.
//! Expected values come from the planning rules and the desktop parity tests for Place now.

use flexweek_app::session::next_week::{
    NextWeekCommitInput, NextWeekRequest, NextWeekRequestInput, next_week_commit, next_week_request,
};
use flexweek_app::session::plan::{
    PlanClock, PlanInput, PlanPreparation, WEEK_OVER, move_to_next_week, prepare_plan,
};
use flexweek_engine::desk::reuse::MAX_WEEK_BLOCKS;
use flexweek_engine::desk::weekmodel::set_clock_24h;
use serde_json::{Map, Value, json};

const WEEK: &str = "2026-09-21"; // Monday
const NEXT_WEEK: &str = "2026-09-28";

fn clock(today_iso: &str, hour: i64, minute: i64) -> PlanClock<'_> {
    PlanClock {
        today_iso,
        hour,
        minute,
        second: 0,
        microsecond: 0,
    }
}

fn homework(id: &str, title: &str, due: &str, estimate_min: i64) -> Value {
    json!({
        "id": id,
        "title": title,
        "due": due,
        "estimate_min": estimate_min,
        "priority": 3,
        "energy": "medium",
        "spread": "one",
        "focus_minutes": 0,
        "focus_sessions": 0,
        "completed": false,
        "planned_min": estimate_min,
        "unplanned_min": 0,
        "done_min": 0,
    })
}

fn flex_block(
    id: &str,
    assignment_id: &str,
    title: &str,
    duration_min: i64,
    days: &[i64],
) -> Value {
    json!({
        "id": id,
        "title": title,
        "kind": "flexible",
        "duration_min": duration_min,
        "days": days,
        "priority": 3,
        "energy": "medium",
        "completed": false,
        "assignment_id": assignment_id,
    })
}

fn locked_block(id: &str, title: &str, start: &str, duration_min: i64, days: &[i64]) -> Value {
    json!({
        "id": id,
        "title": title,
        "kind": "locked",
        "start": start,
        "duration_min": duration_min,
        "days": days,
        "priority": 1,
        "energy": "medium",
        "category": "class",
        "completed": false,
        "missed_days": [],
    })
}

fn map_of(pairs: &[(&str, Value)]) -> Map<String, Value> {
    pairs
        .iter()
        .map(|(k, v)| ((*k).to_string(), v.clone()))
        .collect()
}

fn counter_ids() -> impl FnMut() -> String {
    let mut n = 0usize;
    move || {
        n += 1;
        format!("chunk-{n}")
    }
}

#[allow(clippy::too_many_arguments)]
fn carry(
    block_id: &str,
    moved_id: &str,
    asked_week: &str,
    next_start: &str,
    this_week: &[Value],
    next_week: &[Value],
    next_before: &[Value],
    revision: i64,
    source_week: &[Value],
    targets: &[Value],
    shares: &[Value],
) -> Value {
    json!({
        "block_id": block_id,
        "moved_id": moved_id,
        "asked_week": asked_week,
        "next_start": next_start,
        "this_week": this_week,
        "next_week": next_week,
        "next_before": next_before,
        "revision": revision,
        "source_week": source_week,
        "targets": targets,
        "shares": shares,
    })
}

#[test]
fn a_missing_block_stops_the_request() {
    let assignments = Map::new();
    let basis: Vec<Value> = Vec::new();
    let this_week: Vec<Value> = Vec::new();
    let fetched = json!({});
    let request = next_week_request(NextWeekRequestInput {
        this_week: &this_week,
        fetched: &fetched,
        block_id: "missing",
        asked_week: WEEK,
        due: None,
        next_start: NEXT_WEEK,
        fresh_id: "fresh",
        assignments: &assignments,
        assignments_basis: &basis,
        preferences: None,
        clock: clock("2026-09-26", 10, 0),
    })
    .unwrap();
    assert_eq!(
        request.to_json(),
        json!({
            "message": "This week changed in another window. Choose More > Reload this week, then try again.",
            "body": null,
            "progress": null,
            "carry": null,
        })
    );
    match request {
        NextWeekRequest::Stop { message } => {
            assert_eq!(
                message,
                "This week changed in another window. Choose More > Reload this week, then try again."
            );
        }
        other => panic!("expected Stop, got {other:?}"),
    }
}

#[test]
fn a_move_error_stops_the_request() {
    let assignments = map_of(&[(
        "sheet",
        homework("sheet", "Math worksheet", "2026-09-30", 60),
    )]);
    let sheet = flex_block(
        "b-sheet",
        "sheet",
        "Math worksheet",
        60,
        &[0, 1, 2, 3, 4, 5, 6],
    );
    let this_week = vec![sheet.clone()];
    let basis = vec![sheet];
    let next_blocks: Vec<Value> = (0..MAX_WEEK_BLOCKS)
        .map(|index| flex_block(&format!("f-{index}"), "other", "Other", 30, &[0]))
        .collect();
    let fetched = json!({"blocks": next_blocks, "revision": 1});
    let request = next_week_request(NextWeekRequestInput {
        this_week: &this_week,
        fetched: &fetched,
        block_id: "b-sheet",
        asked_week: WEEK,
        due: None,
        next_start: NEXT_WEEK,
        fresh_id: "fresh-sheet",
        assignments: &assignments,
        assignments_basis: &basis,
        preferences: None,
        clock: clock("2026-09-26", 10, 0),
    })
    .unwrap();
    assert_eq!(
        request,
        NextWeekRequest::Stop {
            message: format!("next week already has {} blocks", MAX_WEEK_BLOCKS),
        }
    );
}

#[test]
fn a_next_week_that_is_over_stops_the_request() {
    let assignments = Map::new();
    let basis: Vec<Value> = Vec::new();
    let sheet = flex_block(
        "b-sheet",
        "sheet",
        "Math worksheet",
        60,
        &[0, 1, 2, 3, 4, 5, 6],
    );
    let this_week = vec![sheet];
    let fetched = json!({});
    let request = next_week_request(NextWeekRequestInput {
        this_week: &this_week,
        fetched: &fetched,
        block_id: "b-sheet",
        asked_week: WEEK,
        due: None,
        next_start: NEXT_WEEK,
        fresh_id: "fresh-sheet",
        assignments: &assignments,
        assignments_basis: &basis,
        preferences: None,
        clock: clock("2026-10-05", 10, 0),
    })
    .unwrap();
    assert_eq!(
        request,
        NextWeekRequest::Stop {
            message: WEEK_OVER.to_string(),
        }
    );
}

#[test]
fn a_ready_request_matches_prepare_plan_for_the_moved_block() {
    let assignments = map_of(&[(
        "sheet",
        homework("sheet", "Math worksheet", "2026-09-30", 60),
    )]);
    let sheet = flex_block("b-sheet", "sheet", "Math worksheet", 60, &[5, 6]);
    let school = locked_block("school", "School", "08:00", 360, &[0]);
    let this_week = vec![school.clone(), sheet.clone()];
    let next_blocks = vec![school.clone()];
    let basis = vec![sheet.clone()];
    let fetched = json!({"blocks": next_blocks.clone(), "revision": 7});
    let now = clock("2026-09-26", 10, 0);

    let request = next_week_request(NextWeekRequestInput {
        this_week: &this_week,
        fetched: &fetched,
        block_id: "b-sheet",
        asked_week: WEEK,
        due: Some("2026-09-30"),
        next_start: NEXT_WEEK,
        fresh_id: "fresh-sheet",
        assignments: &assignments,
        assignments_basis: &basis,
        preferences: None,
        clock: now,
    })
    .unwrap();
    let (body, progress, carry) = match request {
        NextWeekRequest::Ready {
            body,
            progress,
            carry,
        } => (body, progress, carry),
        other => panic!("expected Ready, got {other:?}"),
    };
    assert_eq!(progress, "Planning\u{2026}");

    let moved = move_to_next_week(
        &this_week,
        &next_blocks,
        "b-sheet",
        Some("2026-09-30"),
        NEXT_WEEK,
        "fresh-sheet",
    )
    .unwrap();
    let named = vec![moved.block_id.clone()];
    let saved_weeks: Vec<String> = Vec::new();
    let prepared_weeks = Map::new();
    let expected = prepare_plan(PlanInput {
        planning: false,
        conflict: false,
        pending_save: false,
        week_start: NEXT_WEEK,
        blocks: &moved.next_week,
        assignments: &assignments,
        assignments_basis: &basis,
        preferences: None,
        saved_weeks: &saved_weeks,
        split_whole: &named,
        clock: now,
        everything: false,
        only: Some(&named),
        earliest_first: true,
        prepared_weeks: Some(&prepared_weeks),
        overdue: None,
        with_rest: false,
    })
    .unwrap();
    let (expected_body, expected_targets, expected_shares, expected_week) = match expected {
        PlanPreparation::Ready {
            body,
            targets,
            shares,
            week,
            ..
        } => (body, targets, shares, week),
        other => panic!("expected Ready, got {other:?}"),
    };

    assert_eq!(body, expected_body);
    assert_eq!(carry["block_id"], "b-sheet");
    assert_eq!(carry["moved_id"], "b-sheet");
    assert_eq!(carry["asked_week"], WEEK);
    assert_eq!(carry["next_start"], NEXT_WEEK);
    assert_eq!(carry["this_week"], json!(moved.this_week));
    assert_eq!(carry["next_week"], json!(moved.next_week));
    assert_eq!(carry["next_before"], json!(next_blocks));
    assert_eq!(carry["revision"], 7);
    assert_eq!(carry["source_week"], json!(expected_week));
    assert_eq!(carry["targets"], json!(expected_targets));
    assert_eq!(carry["shares"], json!(expected_shares));
}

#[test]
fn a_fetched_week_without_blocks_or_revision_uses_empty_and_zero() {
    let assignments = map_of(&[(
        "sheet",
        homework("sheet", "Math worksheet", "2026-09-30", 60),
    )]);
    let sheet = flex_block(
        "b-sheet",
        "sheet",
        "Math worksheet",
        60,
        &[0, 1, 2, 3, 4, 5, 6],
    );
    let this_week = vec![sheet.clone()];
    let basis = vec![sheet.clone()];
    let fetched = json!({});
    let request = next_week_request(NextWeekRequestInput {
        this_week: &this_week,
        fetched: &fetched,
        block_id: "b-sheet",
        asked_week: WEEK,
        due: None,
        next_start: NEXT_WEEK,
        fresh_id: "fresh-sheet",
        assignments: &assignments,
        assignments_basis: &basis,
        preferences: None,
        clock: clock("2026-09-26", 10, 0),
    })
    .unwrap();
    let carry = match request {
        NextWeekRequest::Ready { carry, .. } => carry,
        other => panic!("expected Ready, got {other:?}"),
    };
    assert_eq!(carry["next_before"], json!([]));
    assert_eq!(carry["revision"], 0);

    let fetched = json!({"blocks": null, "revision": null});
    let request = next_week_request(NextWeekRequestInput {
        this_week: &this_week,
        fetched: &fetched,
        block_id: "b-sheet",
        asked_week: WEEK,
        due: None,
        next_start: NEXT_WEEK,
        fresh_id: "fresh-sheet",
        assignments: &assignments,
        assignments_basis: &basis,
        preferences: None,
        clock: clock("2026-09-26", 10, 0),
    })
    .unwrap();
    let carry = match request {
        NextWeekRequest::Ready { carry, .. } => carry,
        other => panic!("expected Ready, got {other:?}"),
    };
    assert_eq!(carry["next_before"], json!([]));
    assert_eq!(carry["revision"], 0);
}

/// A week that does not start on Monday spans two stored weeks, so its revision is a pair.
#[test]
fn a_two_week_revision_is_carried_untouched() {
    let sheet = flex_block(
        "b-sheet",
        "sheet",
        "Math worksheet",
        60,
        &[0, 1, 2, 3, 4, 5, 6],
    );
    let assignments = map_of(&[(
        "sheet",
        homework("sheet", "Math worksheet", "2026-09-30", 60),
    )]);
    let this_week = vec![sheet.clone()];
    let basis = vec![sheet];
    let fetched = json!({"blocks": [], "revision": [3, 4]});
    let request = next_week_request(NextWeekRequestInput {
        this_week: &this_week,
        fetched: &fetched,
        block_id: "b-sheet",
        asked_week: WEEK,
        due: None,
        next_start: NEXT_WEEK,
        fresh_id: "fresh-sheet",
        assignments: &assignments,
        assignments_basis: &basis,
        preferences: None,
        clock: clock("2026-09-26", 10, 0),
    })
    .unwrap();
    let NextWeekRequest::Ready { carry, .. } = request else {
        panic!("expected Ready, got {request:?}");
    };
    let trace = json!({
        "placed": [{
            "id": "b-sheet", "title": "Math worksheet", "kind": "flexible", "start": "17:00",
            "days": [0], "duration_min": 60, "assignment_id": "sheet",
        }],
        "unplaced": [],
        "explanations": [],
    });
    let done = next_week_commit(
        NextWeekCommitInput {
            carry: &carry,
            trace: &trace,
            week_start: WEEK,
            blocks: &this_week,
            assignments: &assignments,
            assignments_basis: &basis,
            preferences: None,
            clock: clock("2026-09-26", 10, 0),
        },
        counter_ids(),
    )
    .unwrap();
    assert_eq!(
        done.apply.unwrap()["prior_updates"][0]["revision"],
        json!([3, 4])
    );
}

#[test]
fn a_commit_refuses_another_week_or_a_deleted_block() {
    let assignments = map_of(&[(
        "sheet",
        homework("sheet", "Math worksheet", "2026-09-30", 60),
    )]);
    let sheet = flex_block("b-sheet", "sheet", "Math worksheet", 60, &[0, 1, 2]);
    let this_week = vec![sheet.clone()];
    let next_week = vec![sheet.clone()];
    let basis = vec![sheet.clone()];
    let trace = json!({"placed": [], "unplaced": [], "explanations": []});
    let carry = carry(
        "b-sheet",
        "b-sheet",
        WEEK,
        NEXT_WEEK,
        &this_week,
        &next_week,
        &[],
        2,
        &next_week,
        &[json!("b-sheet")],
        &[],
    );
    let conflict_words =
        "This week changed in another window. Choose More > Reload this week, then try again.";

    let other_week = next_week_commit(
        NextWeekCommitInput {
            carry: &carry,
            trace: &trace,
            week_start: "2026-09-22",
            blocks: &this_week,
            assignments: &assignments,
            assignments_basis: &basis,
            preferences: None,
            clock: clock("2026-09-26", 10, 0),
        },
        counter_ids(),
    )
    .unwrap();
    assert_eq!(other_week.words, conflict_words);
    assert!(other_week.apply.is_none());
    assert_eq!(
        other_week.to_json(),
        json!({"words": conflict_words, "apply": null})
    );

    let deleted = next_week_commit(
        NextWeekCommitInput {
            carry: &carry,
            trace: &trace,
            week_start: WEEK,
            blocks: &[],
            assignments: &assignments,
            assignments_basis: &basis,
            preferences: None,
            clock: clock("2026-09-26", 10, 0),
        },
        counter_ids(),
    )
    .unwrap();
    assert_eq!(deleted.words, conflict_words);
    assert!(deleted.apply.is_none());
}

#[test]
fn a_commit_with_no_room_next_week_says_so_and_applies_nothing() {
    set_clock_24h(true);
    let assignments = map_of(&[(
        "sheet",
        homework("sheet", "Math worksheet", "2026-09-30", 60),
    )]);
    let sheet = flex_block("b-sheet", "sheet", "Math worksheet", 60, &[0, 1, 2]);
    let this_week = vec![sheet.clone()];
    let next_week = vec![sheet.clone()];
    let basis = vec![sheet.clone()];
    let after_move: Vec<Value> = Vec::new();
    let carry = carry(
        "b-sheet",
        "b-sheet",
        WEEK,
        NEXT_WEEK,
        &after_move,
        &next_week,
        &[],
        1,
        &next_week,
        &[json!("b-sheet")],
        &[],
    );
    let trace = json!({
        "placed": [],
        "unplaced": [sheet],
        "explanations": [],
    });

    let done = next_week_commit(
        NextWeekCommitInput {
            carry: &carry,
            trace: &trace,
            week_start: WEEK,
            blocks: &this_week,
            assignments: &assignments,
            assignments_basis: &basis,
            preferences: None,
            clock: clock("2026-09-26", 10, 0),
        },
        counter_ids(),
    )
    .unwrap();
    assert_eq!(
        done.words,
        "No free time next week for Math worksheet either."
    );
    assert!(done.apply.is_none());
    assert_eq!(
        done.to_json(),
        json!({
            "words": "No free time next week for Math worksheet either.",
            "apply": null,
        })
    );
}

#[test]
fn a_commit_that_places_the_block_says_where_and_builds_one_undo_step() {
    set_clock_24h(true);
    let assignments = map_of(&[(
        "sheet",
        homework("sheet", "Math worksheet", "2026-09-30", 60),
    )]);
    let sheet = flex_block("b-sheet", "sheet", "Math worksheet", 60, &[0, 1, 2]);
    let other = flex_block("b-other", "other", "Other homework", 30, &[1]);
    let this_week = vec![sheet.clone(), other.clone()];
    let next_week = vec![sheet.clone()];
    let basis = vec![sheet.clone()];
    let after_move = vec![other.clone()];
    let carry = carry(
        "b-sheet",
        "b-sheet",
        WEEK,
        NEXT_WEEK,
        &after_move,
        &next_week,
        &[],
        4,
        &next_week,
        &[json!("b-sheet")],
        &[],
    );
    let trace = json!({
        "placed": [{
            "id": "b-sheet",
            "title": "Math worksheet",
            "kind": "flexible",
            "start": "17:00",
            "days": [0],
            "duration_min": 60,
            "assignment_id": "sheet",
        }],
        "unplaced": [],
        "explanations": [],
    });

    let done = next_week_commit(
        NextWeekCommitInput {
            carry: &carry,
            trace: &trace,
            week_start: WEEK,
            blocks: &this_week,
            assignments: &assignments,
            assignments_basis: &basis,
            preferences: None,
            clock: clock("2026-09-26", 10, 0),
        },
        counter_ids(),
    )
    .unwrap();
    assert_eq!(done.words, "Placed Math worksheet next week on Mon 17:00.");
    let apply = done.apply.unwrap();
    assert_eq!(apply["history_label"], "planning the week");
    assert_eq!(apply["dirty"], true);
    let ids: Vec<&str> = apply["blocks"]
        .as_array()
        .unwrap()
        .iter()
        .map(|block| block["id"].as_str().unwrap())
        .collect();
    assert_eq!(ids, vec!["b-other"]);
    assert_eq!(apply["prior_updates"][0]["week_start"], NEXT_WEEK);
    assert_eq!(apply["prior_updates"][0]["before"], json!([]));
    assert_eq!(apply["prior_updates"][0]["revision"], 4);
    let after = apply["prior_updates"][0]["after"].as_array().unwrap();
    let placed = after.iter().find(|block| block["id"] == "b-sheet").unwrap();
    assert_eq!(placed["start"], "17:00");
    assert_eq!(placed["days"], json!([0]));
}

#[test]
fn a_commit_that_splits_adds_the_split_note() {
    set_clock_24h(true);
    let prefs = json!({
        "auto_split_pomodoro": true,
        "timer_work_min": 30,
        "timer_break_min": 15,
        "timer_long_break_min": 30,
        "timer_long_break_every": 4,
    });
    let assignments = map_of(&[("essay", homework("essay", "Essay", "2026-09-30", 90))]);
    let essay = flex_block("b-essay", "essay", "Essay", 90, &[0, 1, 2, 3, 4, 5, 6]);
    let this_week = vec![essay.clone()];
    let next_week = vec![essay.clone()];
    let basis = vec![essay.clone()];
    let after_move: Vec<Value> = Vec::new();
    let carry = carry(
        "b-essay",
        "b-essay",
        WEEK,
        NEXT_WEEK,
        &after_move,
        &next_week,
        &[],
        1,
        &next_week,
        &[json!("b-essay")],
        &[],
    );
    let trace = json!({
        "placed": [{
            "id": "b-essay",
            "title": "Essay",
            "kind": "flexible",
            "start": "17:00",
            "days": [0],
            "duration_min": 120,
            "assignment_id": "essay",
        }],
        "unplaced": [],
        "explanations": [],
    });

    let done = next_week_commit(
        NextWeekCommitInput {
            carry: &carry,
            trace: &trace,
            week_start: WEEK,
            blocks: &this_week,
            assignments: &assignments,
            assignments_basis: &basis,
            preferences: Some(&prefs),
            clock: clock("2026-09-26", 10, 0),
        },
        counter_ids(),
    )
    .unwrap();
    assert_eq!(
        done.words,
        "Placed Essay next week on Mon 17:00. Split 1 into focus sessions and breaks."
    );
    assert!(done.apply.is_some());
}

#[test]
fn a_pinned_passed_block_stays_in_the_open_week() {
    set_clock_24h(true);
    let assignments = map_of(&[(
        "sheet",
        homework("sheet", "Math worksheet", "2026-09-30", 60),
    )]);
    let mut pinned = flex_block("b-pin", "sheet", "Math worksheet", 60, &[1]);
    pinned["start"] = json!("16:00");
    pinned["pinned"] = json!(true);
    let copy = flex_block("fresh-pin", "sheet", "Math worksheet", 60, &[0, 1, 2]);
    let this_week = vec![pinned.clone()];
    let next_week = vec![copy.clone()];
    let basis = vec![copy.clone()];
    let carry = carry(
        "b-pin",
        "fresh-pin",
        WEEK,
        NEXT_WEEK,
        &this_week,
        &next_week,
        &[],
        1,
        &next_week,
        &[json!("fresh-pin")],
        &[],
    );
    let trace = json!({
        "placed": [{
            "id": "fresh-pin",
            "title": "Math worksheet",
            "kind": "flexible",
            "start": "17:00",
            "days": [0],
            "duration_min": 60,
            "assignment_id": "sheet",
        }],
        "unplaced": [],
        "explanations": [],
    });

    let done = next_week_commit(
        NextWeekCommitInput {
            carry: &carry,
            trace: &trace,
            week_start: WEEK,
            blocks: &this_week,
            assignments: &assignments,
            assignments_basis: &basis,
            preferences: None,
            clock: clock("2026-09-26", 10, 0),
        },
        counter_ids(),
    )
    .unwrap();
    assert_eq!(done.words, "Placed Math worksheet next week on Mon 17:00.");
    let apply = done.apply.unwrap();
    let ids: Vec<&str> = apply["blocks"]
        .as_array()
        .unwrap()
        .iter()
        .map(|block| block["id"].as_str().unwrap())
        .collect();
    assert_eq!(ids, vec!["b-pin"]);
}

#[test]
fn a_block_added_to_the_open_week_meanwhile_is_kept() {
    set_clock_24h(true);
    let assignments = map_of(&[(
        "sheet",
        homework("sheet", "Math worksheet", "2026-09-30", 60),
    )]);
    let sheet = flex_block("b-sheet", "sheet", "Math worksheet", 60, &[0, 1, 2]);
    let other = flex_block("b-other", "other", "Other homework", 30, &[1]);
    let added = flex_block("b-added", "added", "Added homework", 30, &[2]);
    let now_blocks = vec![sheet.clone(), other.clone(), added.clone()];
    let next_week = vec![sheet.clone()];
    let basis = vec![sheet.clone()];
    let after_move = vec![other.clone()];
    let carry = carry(
        "b-sheet",
        "b-sheet",
        WEEK,
        NEXT_WEEK,
        &after_move,
        &next_week,
        &[],
        1,
        &next_week,
        &[json!("b-sheet")],
        &[],
    );
    let trace = json!({
        "placed": [{
            "id": "b-sheet",
            "title": "Math worksheet",
            "kind": "flexible",
            "start": "17:00",
            "days": [0],
            "duration_min": 60,
            "assignment_id": "sheet",
        }],
        "unplaced": [],
        "explanations": [],
    });

    let done = next_week_commit(
        NextWeekCommitInput {
            carry: &carry,
            trace: &trace,
            week_start: WEEK,
            blocks: &now_blocks,
            assignments: &assignments,
            assignments_basis: &basis,
            preferences: None,
            clock: clock("2026-09-26", 10, 0),
        },
        counter_ids(),
    )
    .unwrap();
    let apply = done.apply.unwrap();
    let ids: Vec<&str> = apply["blocks"]
        .as_array()
        .unwrap()
        .iter()
        .map(|block| block["id"].as_str().unwrap())
        .collect();
    assert_eq!(ids, vec!["b-other", "b-added"]);
}
