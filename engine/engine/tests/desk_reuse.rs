//! Rust twin of `desktop/tests/test_reuse.py`: clipboard, collision and unfinished helpers.

mod common;

use common::desk::{object, with};
use flexweek_engine::desk::calendar::days_through;
use flexweek_engine::desk::clipboard;
use flexweek_engine::desk::grid::{due_day_of, first_plannable_day as first_day};
use flexweek_engine::desk::planning;
use flexweek_engine::desk::reuse::{
    MAX_WEEK_BLOCKS, copied_fixed_block, copied_homework_block, planner_title, restore_point_label,
    running_late_refusal, week_label,
};
use flexweek_engine::time::SLOT_MIN;
use serde_json::{Map, Value, json};
use std::collections::{BTreeMap, BTreeSet, HashSet};

// The calls below encode their arguments as the Python wrappers in desktop/native/reuse.py do
// (sets as lists, an absent value as null) and unwrap the engine's result; nothing else.

fn occurrence_days(block: &Value) -> Vec<i64> {
    let days = planning::occurrence_days(block).expect("days");
    days.iter()
        .map(|day| day.as_i64().expect("a day"))
        .collect()
}

fn apply_plan(
    blocks: &[Value],
    trace: Option<&Value>,
    targets: Option<&HashSet<String>>,
    assignments: Option<&Map<String, Value>>,
    week_start: Option<&str>,
) -> Vec<Value> {
    let targets = targets.map(|set| {
        let mut sorted: Vec<&String> = set.iter().collect();
        sorted.sort();
        json!(sorted)
    });
    let assignments = assignments.map(|map| Value::Object(map.clone()));
    planning::apply_plan(
        &json!(blocks),
        trace.unwrap_or(&Value::Null),
        targets.as_ref(),
        assignments.as_ref(),
        week_start,
    )
    .expect("a plan")
}

fn clear_stale_pins(blocks: &[Value]) -> Vec<Value> {
    planning::clear_stale_pins(&json!(blocks)).expect("blocks")
}

fn available_homework_minutes(
    assignment: Option<&Value>,
    blocks: &[Value],
    committed: Option<&[Value]>,
) -> i64 {
    planning::available_homework_minutes(
        assignment.unwrap_or(&Value::Null),
        &json!(blocks),
        &committed.map_or(Value::Null, |list| json!(list)),
    )
    .expect("minutes")
}

fn capacity_problem(existing: i64, added: i64, label: &str) -> String {
    planning::capacity_problem(existing, added, label)
}

fn clipboard_fingerprint(items: &[Value]) -> String {
    planning::clipboard_fingerprint(&json!(items)).expect("a fingerprint")
}

fn late_locked_line(block: &Value, moved: i64) -> String {
    planning::late_locked_line(block, &json!(moved)).expect("a line")
}

fn running_late_block(day: i64, from_start: &str, minutes: i64, block_id: &str) -> Value {
    planning::running_late_block(&json!(day), from_start, minutes, &json!(block_id))
        .expect("a block")
}

fn settle_placements(
    blocks: &[Value],
    assignments: &Map<String, Value>,
    week_start: &str,
    keep: &[String],
) -> (Vec<Value>, Vec<Value>) {
    let mut sorted = keep.to_vec();
    sorted.sort();
    let (kept, lost) = planning::settle_placements(
        &json!(blocks),
        &Value::Object(assignments.clone()),
        week_start,
        &json!(sorted),
        true,
    )
    .expect("a week");
    (kept.as_array().expect("blocks").clone(), lost)
}

fn solve_request(
    blocks: &[Value],
    assignments: &Map<String, Value>,
    week_start: &str,
    everything: bool,
    only: Option<&[String]>,
    not_before: Option<(i64, i64)>,
) -> (Vec<Value>, Vec<String>) {
    let only = only.map(|ids| {
        let mut sorted = ids.to_vec();
        sorted.sort();
        json!(sorted)
    });
    let not_before = not_before.map(|(day, minute)| json!([day, minute]));
    let (payload, targets) = planning::solve_request(
        &json!(blocks),
        &Value::Object(assignments.clone()),
        week_start,
        everything,
        only.as_ref(),
        not_before.as_ref(),
        false,
    )
    .expect("a request");
    let targets = targets
        .iter()
        .map(|id| id.as_str().expect("an id").to_string())
        .collect();
    (payload, targets)
}

fn proposals_from_clipboard(
    items: &[Value],
    kind: &str,
    week_start: &str,
    target_day: i64,
    target_start: Option<&str>,
    assignments: &Map<String, Value>,
    available: &Map<String, Value>,
) -> Vec<Value> {
    clipboard::proposals_from_clipboard(
        &json!(items),
        kind,
        week_start,
        target_day,
        target_start,
        &Value::Object(assignments.clone()),
        &Value::Object(available.clone()),
    )
    .expect("rows")
}

fn merge_preview_rows(rows: &[Value], operation_id: &str) -> Vec<Value> {
    clipboard::merge_preview_rows(&json!(rows), operation_id).expect("groups")
}

fn routine_source_blocks(blocks: &[Value]) -> Vec<Value> {
    clipboard::routine_source_blocks(&json!(blocks)).expect("sources")
}

fn routine_template(block: &Value, template_id: &str) -> Value {
    clipboard::routine_template(block, template_id).expect("a template")
}

fn routine_rows(routine: &Value, week_start: &str, allowed_days: &[Value]) -> Vec<Value> {
    clipboard::routine_rows(routine, week_start, &json!(allowed_days)).expect("rows")
}

fn unfinished_items(
    assignments: &Map<String, Value>,
    saved_weeks: &[Value],
    week_start: &str,
    blocks: &[Value],
    committed: &[Value],
) -> Vec<Value> {
    clipboard::unfinished_items(
        &Value::Object(assignments.clone()),
        &json!(saved_weeks),
        week_start,
        &json!(blocks),
        &json!(committed),
    )
    .expect("items")
}

fn soccer() -> Value {
    json!({
        "id": "soccer",
        "title": "Soccer",
        "kind": "locked",
        "duration_min": 60,
        "days": [0, 2],
        "start": "16:00",
        "category": "exercise",
    })
}

fn essay() -> Value {
    json!({
        "id": "essay",
        "title": "Essay",
        "estimate_min": 90,
        "focus_minutes": 0,
        "unplanned_min": 90,
        "completed": false,
        "due": "2026-09-11T21:00",
    })
}

fn ids(list: &[&str]) -> BTreeSet<String> {
    list.iter().map(|id| (*id).to_string()).collect()
}

fn message_of(note: &Value) -> &str {
    note["message"].as_str().expect("message")
}

#[test]
fn test_completed_flexible_pins_to_completed_day_only() {
    let done = json!({
        "id": "sess",
        "kind": "flexible",
        "days": [1, 3],
        "completed": true,
        "completed_day": 3,
        "start": "16:00",
    });
    assert_eq!(occurrence_days(&done), [3]);
    let open_work = with(
        done.clone(),
        json!({"completed": false, "completed_day": null}),
    );
    assert_eq!(occurrence_days(&open_work), [1, 3]);
    let unpinned = with(done, json!({"completed_day": null}));
    assert_eq!(occurrence_days(&unpinned), Vec::<i64>::new());
}

#[test]
fn test_copied_fixed_block_drops_homework_and_timer_state() {
    let source = with(
        soccer(),
        json!({
            "assignment_id": "essay",
            "completed": true,
            "missed_days": [0],
            "focus_minutes": 15,
            "pomodoro_role": "work",
        }),
    );
    let copy = copied_fixed_block(&source, &[1], "copy-1").expect("a copy");
    assert_eq!(copy["id"], "copy-1");
    assert_eq!(copy["kind"], "locked");
    assert_eq!(copy["days"], json!([1]));
    assert_eq!(copy["completed"], json!(false));
    assert_eq!(copy["missed_days"], json!([]));
    assert_eq!(copy["focus_minutes"], 0);
    assert!(copy.get("assignment_id").is_none());
    assert!(copy.get("pomodoro_role").is_none());
}

#[test]
fn test_homework_paste_keeps_assignment_identity_and_shares_remaining_time() {
    let assignment = essay();
    let session = json!({
        "id": "sess",
        "assignment_id": "essay",
        "title": "Essay",
        "kind": "flexible",
        "duration_min": 60,
        "days": [1],
    });
    let items = [
        json!({"block": session, "source_day": 1, "scope": "occurrence", "group_id": "g1"}),
        json!({"block": session, "source_day": 1, "scope": "occurrence", "group_id": "g2"}),
    ];
    let rows = proposals_from_clipboard(
        &items,
        "day",
        "2026-09-07",
        3,
        None,
        &object(json!({"essay": assignment})),
        &object(json!({"essay": 90})),
    );
    assert_eq!(rows[0]["checked"], json!(true));
    assert_eq!(rows[0]["block"]["assignment_id"], "essay");
    assert_eq!(rows[0]["block"]["duration_min"], 60);
    assert_eq!(rows[0]["block"]["kind"], "flexible");
    let start = rows[0]["block"].get("start");
    assert!(
        start.is_none_or(|start| start.is_null() || start == ""),
        "{start:?}"
    );
    assert_eq!(rows[1]["checked"], json!(true));
    assert_eq!(rows[1]["block"]["duration_min"], 30);
}

#[test]
fn test_a_second_homework_paste_is_invalid_when_nothing_remains() {
    let assignment = essay();
    let session = json!({
        "id": "sess",
        "assignment_id": "essay",
        "title": "Essay",
        "kind": "flexible",
        "duration_min": 90,
        "days": [1],
    });
    let items = [
        json!({"block": session, "source_day": 1, "scope": "occurrence", "group_id": "g1"}),
        json!({"block": session, "source_day": 1, "scope": "occurrence", "group_id": "g2"}),
    ];
    let rows = proposals_from_clipboard(
        &items,
        "block",
        "2026-09-07",
        2,
        None,
        &object(json!({"essay": assignment})),
        &object(json!({"essay": 90})),
    );
    assert_eq!(rows[1]["checked"], json!(false));
    assert_eq!(
        rows[1]["invalid"],
        "No unplanned time remains for this homework."
    );
}

#[test]
fn test_paste_of_a_fixed_block_onto_the_same_slot_conflicts() {
    let source = soccer();
    let items =
        [json!({"block": source, "source_day": 0, "scope": "occurrence", "group_id": "g1"})];
    let mut rows = proposals_from_clipboard(
        &items,
        "block",
        "2026-09-07",
        0,
        Some("16:00"),
        &Map::new(),
        &Map::new(),
    );
    let existing = [source];
    // The binding finds this row's place by identity. JSON has not got that, so the engine is
    // told skip is 0, the only row.
    assert_eq!(
        clipboard::row_conflict(&rows[0], &json!(rows), &json!(existing), Some(0))
            .expect("a verdict"),
        Some(json!("Soccer"))
    );
    rows[0]["block"]["start"] = json!("18:00");
    assert_eq!(
        clipboard::row_conflict(&rows[0], &json!(rows), &json!(existing), Some(0))
            .expect("a verdict"),
        None
    );
}

#[test]
fn test_adjacent_blocks_do_not_conflict() {
    let existing = [soccer()];
    let row = json!({
        "week_start": "2026-09-07",
        "day": 0,
        "fixed": true,
        "checked": true,
        "block": {"title": "Piano", "start": "17:00", "duration_min": 30, "days": [0]},
    });
    assert_eq!(
        clipboard::row_conflict(&row, &json!([&row]), &json!(existing), Some(0))
            .expect("a verdict"),
        None
    );
}

#[test]
fn test_capacity_problem_uses_merged_block_count() {
    let rows = proposals_from_clipboard(
        &[json!({"block": soccer(), "source_day": 0, "scope": "series", "group_id": "g1"})],
        "block",
        "2026-09-07",
        1,
        None,
        &Map::new(),
        &Map::new(),
    );
    let groups = merge_preview_rows(&rows, "00000000-0000-4000-8000-000000000001");
    assert_eq!(groups.len(), 1);
    assert_eq!(groups[0]["block"]["days"], json!([0, 2]));
    assert!(
        groups[0]["block"]["id"]
            .as_str()
            .expect("id")
            .starts_with("b-stage3-")
    );
    assert!(!capacity_problem(100, 1, "This week").is_empty());
    assert!(capacity_problem(99, 1, "This week").is_empty());
    assert_eq!(MAX_WEEK_BLOCKS, 100);
}

#[test]
fn test_available_minutes_follow_dirty_sessions_on_the_open_week() {
    let mut assignment = essay();
    assert_eq!(
        available_homework_minutes(Some(&assignment), &[], Some(&[])),
        90
    );
    assignment["unplanned_min"] = json!(60);
    let committed = vec![copied_homework_block(&assignment, 1, 30, "here").expect("a block")];
    assert_eq!(
        available_homework_minutes(Some(&assignment), &committed, Some(&committed)),
        60
    );
    let mut draft = committed.clone();
    draft.push(copied_homework_block(&assignment, 2, 30, "extra").expect("a block"));
    assert_eq!(
        available_homework_minutes(Some(&assignment), &draft, Some(&committed)),
        30
    );
}

#[test]
fn test_unfinished_needs_an_earlier_saved_week_and_a_slot_of_remaining_time() {
    let mut assignment = essay();
    let earlier = [json!("2026-08-31")];
    let same = [json!("2026-09-07")];
    let listed = |assignment: &Value, saved: &[Value]| {
        unfinished_items(
            &object(json!({"essay": assignment})),
            saved,
            "2026-09-07",
            &[],
            &[],
        )
    };
    let items = listed(&assignment, &earlier);
    assert_eq!(items[0]["id"], "essay");
    assert_eq!(items[0]["remaining_min"], 90);
    assert_eq!(listed(&assignment, &same), Vec::<Value>::new());
    assignment["unplanned_min"] = json!(10);
    assert_eq!(listed(&assignment, &earlier), Vec::<Value>::new());
}

#[test]
fn test_unfinished_lists_a_morning_deadline_before_one_with_no_time() {
    let morning = with(essay(), json!({"id": "quiz", "due": "2026-09-11T09:00"}));
    let untimed = with(essay(), json!({"id": "paper", "due": "2026-09-11"}));
    let items = unfinished_items(
        &object(json!({"quiz": morning, "paper": untimed})),
        &[json!("2026-08-31")],
        "2026-09-07",
        &[],
        &[],
    );
    let order: Vec<&Value> = items.iter().map(|item| &item["id"]).collect();
    assert_eq!(order, ["quiz", "paper"]);
}

#[test]
fn test_left_over_requires_a_session_in_an_earlier_saved_week() {
    let overdue = with(essay(), json!({"id": "bio", "due": "2026-10-14"}));
    let no_past_session = with(essay(), json!({"id": "lab", "due": "2026-10-21"}));
    let past_session = with(
        essay(),
        json!({"id": "history", "due": "2026-10-21", "session_weeks": ["2026-10-05"]}),
    );
    let current_session = with(
        essay(),
        json!({"id": "math", "due": "2026-10-21", "session_weeks": ["2026-10-12"]}),
    );
    let items = clipboard::left_over_items(
        &json!({"bio": overdue, "lab": no_past_session, "history": past_session, "math": current_session}),
        &json!(["2026-10-05"]),
        "2026-10-12",
        "2026-10-17T10:00",
        &json!([{"id": "bio-session", "assignment_id": "bio", "duration_min": 60}]),
        &json!([]),
    )
    .expect("left-over items");
    let states: std::collections::BTreeMap<_, _> = items
        .iter()
        .map(|item| {
            (
                item["id"].as_str().unwrap(),
                item["left_over_state"].as_str().unwrap(),
            )
        })
        .collect();
    assert_eq!(states["bio"], "overdue");
    assert!(
        !states.contains_key("lab"),
        "an earlier saved week alone is not a past session"
    );
    assert_eq!(states["history"], "left_from_last_week");
    assert!(
        !states.contains_key("math"),
        "a session in today's week is not from last week"
    );
}

#[test]
fn test_overdue_minutes_are_the_ones_that_have_no_slot() {
    // J36: time already placed is not left over. A 2 h essay with a 1 h session at 15:00 has 60 minutes
    // with no slot; with a second session waiting for a time, those 60 minutes have none either; with
    // both sessions placed, nothing is left.
    let placed = json!({"id": "session", "assignment_id": "essay", "duration_min": 60, "start": "15:00", "days": [2]});
    let waiting = json!({"id": "rest", "assignment_id": "essay", "duration_min": 60, "days": [2]});
    let placed_too = json!({"id": "rest", "assignment_id": "essay", "duration_min": 60, "start": "17:00", "days": [2]});
    let one_session_saved = json!([{"assignment_id": "essay", "duration_min": 60}]);
    let both_saved = json!([
        {"assignment_id": "essay", "duration_min": 60},
        {"assignment_id": "essay", "duration_min": 60}
    ]);
    for (blocks, committed, planned_min, expected) in [
        (
            json!([placed.clone()]),
            one_session_saved.clone(),
            60,
            Some(60),
        ),
        (
            json!([placed.clone(), waiting]),
            both_saved.clone(),
            120,
            Some(60),
        ),
        (json!([placed.clone(), placed_too]), both_saved, 120, None),
    ] {
        let assignment = with(
            essay(),
            json!({"estimate_min": 120, "planned_min": planned_min, "unplanned_min": 120 - planned_min, "due": "2026-10-16"}),
        );
        let items = clipboard::left_over_items(
            &json!({"essay": assignment}),
            &json!([]),
            "2026-10-12",
            "2026-10-17T10:00",
            &blocks,
            &committed,
        )
        .unwrap();
        match expected {
            Some(minutes) => {
                assert_eq!(items.len(), 1);
                assert_eq!(items[0]["remaining_min"], minutes);
            }
            None => assert!(
                items.is_empty(),
                "a placed homework is not overdue: {items:?}"
            ),
        }
    }
}

#[test]
fn test_overdue_left_subtracts_focus_and_sessions_ticked_done() {
    let essay_2h = with(
        essay(),
        json!({"estimate_min": 120, "unplanned_min": 120, "due": "2026-10-16"}),
    );
    let done_hour =
        json!({"id": "done", "assignment_id": "essay", "duration_min": 60, "completed": true});
    let open_hour =
        json!({"id": "open", "assignment_id": "essay", "duration_min": 60, "completed": false});
    // 2 h essay, 1 h session ticked done: 1 h left. Done time is the larger of focus and ticked time, so
    // 30 min of focus changes nothing and 90 min of focus leaves 30 min. An unticked session is not done.
    for (focus, blocks, expected) in [
        (0, json!([done_hour.clone()]), 60),
        (30, json!([done_hour.clone()]), 60),
        (90, json!([done_hour.clone()]), 30),
        (0, json!([open_hour]), 120),
    ] {
        let assignment = with(essay_2h.clone(), json!({"focus_minutes": focus}));
        let items = clipboard::left_over_items(
            &json!({"essay": assignment}),
            &json!([]),
            "2026-10-12",
            "2026-10-17T10:00",
            &blocks,
            &json!([]),
        )
        .unwrap();
        assert_eq!(items.len(), 1);
        assert_eq!(items[0]["left_over_state"], "overdue");
        assert_eq!(items[0]["remaining_min"], expected);
    }
}

#[test]
fn test_left_from_last_week_subtracts_focus_and_sessions_ticked_done() {
    // Same rule as overdue: a carried 2 h essay with a 1 h session ticked done has 1 h left. Done time is
    // the larger of focus and ticked time: 30 min of focus changes nothing, 90 min leaves 30 min. An
    // unticked session does not count as done.
    let carried_2h = with(
        essay(),
        json!({"estimate_min": 120, "unplanned_min": 120, "due": "2026-10-21", "session_weeks": ["2026-10-05"]}),
    );
    let done_hour =
        json!({"id": "done", "assignment_id": "essay", "duration_min": 60, "completed": true});
    let open_hour =
        json!({"id": "open", "assignment_id": "essay", "duration_min": 60, "completed": false});
    for (focus, blocks, expected) in [
        (0, json!([done_hour.clone()]), 60),
        (30, json!([done_hour.clone()]), 60),
        (90, json!([done_hour.clone()]), 30),
        (0, json!([open_hour]), 120),
    ] {
        let assignment = with(carried_2h.clone(), json!({"focus_minutes": focus}));
        let items = clipboard::left_over_items(
            &json!({"essay": assignment}),
            &json!(["2026-10-05"]),
            "2026-10-12",
            "2026-10-12T10:00",
            &blocks,
            &json!([]),
        )
        .unwrap();
        assert_eq!(items.len(), 1);
        assert_eq!(items[0]["left_over_state"], "left_from_last_week");
        assert_eq!(items[0]["remaining_min"], expected);
    }
}

fn carried_project(estimate: i64, focus: i64, planned: i64) -> Value {
    with(
        essay(),
        json!({
            "estimate_min": estimate, "focus_minutes": focus, "planned_min": planned,
            "unplanned_min": (estimate - focus - planned).max(0), "due": "2026-10-26",
            "session_weeks": ["2026-10-05", "2026-10-12"],
        }),
    )
}

fn placed_hours(minutes: i64) -> Value {
    json!({"id": "now", "assignment_id": "essay", "duration_min": minutes, "start": "15:00",
           "days": [2], "completed": false})
}

fn carried_line(assignment: Value, week: Value) -> Vec<Value> {
    clipboard::left_over_items(
        &json!({"essay": assignment}),
        &json!(["2026-10-05"]),
        "2026-10-12",
        "2026-10-12T10:00",
        &week,
        &week,
    )
    .expect("left-over items")
}

#[test]
fn test_left_from_last_week_is_not_listed_for_time_already_planned() {
    // Audit F-009: a 4 h project, 2 h worked last week by focus, the other 2 h placed this week.
    let items = carried_line(carried_project(240, 120, 120), json!([placed_hours(120)]));
    assert_eq!(items, Vec::<Value>::new());
}

#[test]
fn test_left_from_last_week_lists_only_the_minutes_with_no_time() {
    // 1 h placed last week, not done, nothing this week: the whole hour has no time.
    let items = carried_line(carried_project(60, 0, 0), json!([]));
    assert_eq!(items.len(), 1);
    assert_eq!(items[0]["left_over_state"], "left_from_last_week");
    assert_eq!(items[0]["remaining_min"], 60);
    // 3 h estimate, 1 h planned this week: 2 h have no time.
    let items = carried_line(carried_project(180, 0, 60), json!([placed_hours(60)]));
    assert_eq!(items.len(), 1);
    assert_eq!(items[0]["remaining_min"], 120);
}

#[test]
fn test_left_from_last_week_credits_sessions_ticked_done_in_any_saved_week() {
    // 60 min whose only session was ticked done last week: the server lists done_min 60, nothing is left.
    let mut done_last_week = carried_project(60, 0, 0);
    done_last_week["done_min"] = json!(60);
    assert_eq!(carried_line(done_last_week, json!([])), Vec::<Value>::new());
    // 120 min with an hour ticked done last week and nothing planned: 60 are left.
    let mut half = carried_project(120, 0, 0);
    half["done_min"] = json!(60);
    let items = carried_line(half, json!([]));
    assert_eq!(items[0]["remaining_min"], 60);
}

#[test]
fn test_left_from_last_week_counts_a_session_whose_time_has_passed() {
    // 2 h homework, nothing done. This week's hour was planned for Monday 08:00 and it is Monday 10:00:
    // the screens read that session as having no time (`without_missed_times`), so 60 of the 120 wait
    // for a time and the other 60 are in no session at all: 120 are left, none of them done.
    let assignments = json!({"essay": carried_project(120, 0, 60)});
    let saved = vec![json!({
        "id": "now", "assignment_id": "essay", "kind": "flexible", "duration_min": 60, "start": "08:00",
        "days": [0], "completed": false,
    })];
    let at_ten = json!([0, 10 * 60]);
    let open_week =
        planning::without_missed_times(&saved, &assignments, &saved, Some(&at_ten)).unwrap();
    assert_eq!(
        open_week[0]["start"],
        Value::Null,
        "the passed hour has no time now"
    );
    let items = clipboard::left_over_items(
        &assignments,
        &json!(["2026-10-05"]),
        "2026-10-12",
        "2026-10-12T10:00",
        &json!(open_week),
        &json!(saved),
    )
    .unwrap();
    assert_eq!(items.len(), 1);
    assert_eq!(items[0]["remaining_min"], 120);
    // The same hour still ahead (08:00 at 07:00) holds its time: 120 - 60 planned = 60 have no time.
    let early = json!([0, 7 * 60]);
    let ahead = planning::without_missed_times(&saved, &assignments, &saved, Some(&early)).unwrap();
    let items = clipboard::left_over_items(
        &assignments,
        &json!(["2026-10-05"]),
        "2026-10-12",
        "2026-10-12T07:00",
        &json!(ahead),
        &json!(saved),
    )
    .unwrap();
    assert_eq!(items[0]["remaining_min"], 60);
}

#[test]
fn test_block_without_duration_counts_as_zero_minutes_in_both_states() {
    // A completed block with no length counts as 0 minutes, so the 2 h essay keeps all 2 h.
    // An unticked block with no length is not read at all in either state.
    let untimed_done = json!({"id": "done", "assignment_id": "essay", "completed": true});
    let untimed_open = json!({"id": "open", "assignment_id": "essay", "completed": false});
    let overdue = with(
        essay(),
        json!({"estimate_min": 120, "unplanned_min": 120, "due": "2026-10-16"}),
    );
    let carried = with(
        essay(),
        json!({"estimate_min": 120, "unplanned_min": 120, "due": "2026-10-21", "session_weeks": ["2026-10-05"]}),
    );
    for (assignment, saved, now, state) in [
        (overdue, json!([]), "2026-10-17T10:00", "overdue"),
        (
            carried,
            json!(["2026-10-05"]),
            "2026-10-12T10:00",
            "left_from_last_week",
        ),
    ] {
        for blocks in [json!([untimed_done.clone()]), json!([untimed_open.clone()])] {
            let items = clipboard::left_over_items(
                &json!({"essay": assignment}),
                &saved,
                "2026-10-12",
                now,
                &blocks,
                &json!([]),
            )
            .expect("a block with no length must not be an error");
            assert_eq!(items.len(), 1);
            assert_eq!(items[0]["left_over_state"], state);
            assert_eq!(items[0]["remaining_min"], 120);
        }
    }
}

#[test]
fn test_after_deadline_exception_preserves_only_the_named_session() {
    let blocks = json!([
        {"id": "bio-session", "assignment_id": "bio", "kind": "flexible", "duration_min": 60, "days": [5], "start": "11:00", "title": "Bio"},
        {"id": "math-session", "assignment_id": "math", "kind": "flexible", "duration_min": 60, "days": [5], "start": "12:00", "title": "Math"}
    ]);
    let assignments = json!({"bio": {"due": "2026-10-16"}, "math": {"due": "2026-10-16"}});
    let (kept, lost) = planning::settle_placements_after_deadline(
        &blocks,
        &assignments,
        "2026-10-12",
        &json!([]),
        true,
        &json!(["bio-session"]),
    )
    .unwrap();
    assert_eq!(kept[0]["start"], "11:00");
    assert_eq!(kept[1]["start"], Value::Null);
    assert_eq!(lost.len(), 1);
    assert_eq!(lost[0]["block_id"], "math-session");
}

#[test]
fn test_days_through_due_matches_the_web_planner() {
    assert_eq!(
        due_day_of(&json!("2026-09-11T08:10"), "2026-09-07").expect("a day"),
        Some(4)
    );
    assert_eq!(days_through(Some(4), 2), vec![2, 3, 4]);
    assert_eq!(days_through(Some(1), 3), vec![1]);
    // The Python test reads the real clock and only asks for a weekday index; the engine takes today
    // as an argument, so one day inside the week and one outside stand in for it.
    for today in ["2026-09-09", "2026-01-01"] {
        assert!(
            (0..7).contains(&first_day("2026-09-07", today).expect("a day")),
            "{today}"
        );
    }
}

#[test]
fn test_routines_are_locked_times_without_homework_or_pomodoro() {
    let blocks = [
        soccer(),
        copied_homework_block(&essay(), 1, 60, "hw").expect("a block"),
        with(soccer(), json!({"id": "chunk", "pomodoro_role": "work"})),
    ];
    let sources = routine_source_blocks(&blocks);
    let source_ids: Vec<&Value> = sources.iter().map(|block| &block["id"]).collect();
    assert_eq!(source_ids, ["soccer"]);
    let template = routine_template(&soccer(), "t1");
    assert_eq!(template["template_id"], "t1");
    assert!(template.get("assignment_id").is_none());
    let routine = json!({"name": "Sports", "blocks": [template]});
    let allowed: Vec<Value> = (0..5).map(|day| json!(day)).collect();
    let rows = routine_rows(&routine, "2026-09-14", &allowed);
    let days: Vec<&Value> = rows.iter().map(|row| &row["day"]).collect();
    assert_eq!(days, [0, 2]);
    assert!(rows.iter().all(|row| row["fixed"] == json!(true)));
}

#[test]
fn test_copying_a_series_leaves_out_its_removed_days_and_a_fully_removed_block() {
    let school = json!({"id": "school", "title": "School", "kind": "locked", "duration_min": 60,
        "days": [0, 1, 2], "start": "08:00", "removed_days": [1]});
    let gone = json!({"id": "activity-1", "title": "Guitar", "kind": "locked", "duration_min": 60,
        "days": [3], "start": "16:00", "removed_days": [3]});
    let items = [
        json!({"block": school, "source_day": 0, "scope": "series", "group_id": "g1"}),
        json!({"block": gone, "source_day": 3, "scope": "series", "group_id": "g2"}),
    ];
    let rows = proposals_from_clipboard(
        &items,
        "day",
        "2026-09-07",
        0,
        None,
        &Map::new(),
        &Map::new(),
    );
    let landed: Vec<(&Value, &Value)> = rows
        .iter()
        .map(|row| (&row["block"]["title"], &row["day"]))
        .collect();
    assert_eq!(
        landed,
        [(&json!("School"), &json!(0)), (&json!("School"), &json!(2))]
    );
}

#[test]
fn test_a_routine_saved_from_a_week_leaves_out_removed_days() {
    let school = json!({"id": "school", "title": "School", "kind": "locked", "duration_min": 60,
        "days": [0, 1, 2], "start": "08:00", "removed_days": [1]});
    let gone = json!({"id": "activity-1", "title": "Guitar", "kind": "locked", "duration_min": 60,
        "days": [3], "start": "16:00", "removed_days": [3]});
    let sources = routine_source_blocks(&[school, gone, soccer()]);
    let ids: Vec<&Value> = sources.iter().map(|block| &block["id"]).collect();
    assert_eq!(ids, ["school", "soccer"]);
    assert_eq!(sources[0]["days"], json!([0, 2]));
    assert!(sources[0].get("removed_days").is_none());
    let template = routine_template(&sources[0], "t1");
    assert_eq!(template["days"], json!([0, 2]));
}

#[test]
fn test_running_late_occupies_from_a_snapped_start_until_the_day_end() {
    let block = running_late_block(0, "22:30", 60, "b-late-1");
    assert_eq!(block["title"], "Running late");
    assert_eq!(block["kind"], "locked");
    assert_eq!(block["start"], "22:30");
    assert_eq!(block["duration_min"], 60);
    assert_eq!(block["category"], "downtime");
    let today = "2026-09-14";
    assert_eq!(
        running_late_refusal("2026-09-14", today, false, false, 0),
        None
    );
    let elsewhere = running_late_refusal("2026-09-07", today, false, false, 0).unwrap_or("");
    assert!(
        elsewhere.to_lowercase().contains("this week"),
        "{elsewhere:?}"
    );
    assert_eq!(
        running_late_refusal("2026-09-14", today, true, false, 0),
        Some("Saving your last change… Try Running late again in a moment.")
    );
    assert_eq!(
        running_late_refusal("2026-09-14", today, false, true, 0),
        Some(
            "This week changed in another window. Choose More > Reload this week, then try again."
        )
    );
}

#[test]
fn test_late_locked_line_names_the_interval_and_what_moved() {
    let block = running_late_block(0, "19:00", 30, "b-late-1");
    assert_eq!(
        late_locked_line(&block, 2),
        "Running late: 19:00–19:30 is now locked. 2 moved."
    );
    assert_eq!(
        late_locked_line(&block, 0),
        "Running late: 19:00–19:30 is now locked. Nothing had to move."
    );
}

#[test]
fn test_restore_point_labels_fit_eighty_characters() {
    let label = restore_point_label(&format!("Before applying {} to 2026-09-14", "A".repeat(80)));
    assert_eq!(label.chars().count(), 80);
    assert!(label.ends_with('…'));
}

#[test]
fn test_clipboard_fingerprint_ignores_group_ids() {
    let left =
        [json!({"block": soccer(), "source_day": 0, "scope": "occurrence", "group_id": "a"})];
    let right =
        [json!({"block": soccer(), "source_day": 0, "scope": "occurrence", "group_id": "b"})];
    assert_eq!(clipboard_fingerprint(&left), clipboard_fingerprint(&right));
    assert_eq!(SLOT_MIN, 15);
}

#[test]
fn test_apply_plan_writes_solver_starts_onto_the_week() {
    let blocks = [
        json!({"id": "essay", "title": "Essay", "kind": "flexible", "days": [0, 1, 2], "duration_min": 60}),
        json!({
            "id": "school", "title": "School", "kind": "locked", "days": [0], "start": "08:00",
            "duration_min": 390,
        }),
    ];
    let trace = json!({
        "placed": [
            {
                "id": "essay", "title": "Essay", "kind": "flexible", "days": [1], "start": "16:00",
                "duration_min": 60,
            },
            {
                "id": "school", "title": "School", "kind": "locked", "days": [0], "start": "08:00",
                "duration_min": 390,
            },
        ],
        "unplaced": [],
    });
    let planned = apply_plan(&blocks, Some(&trace), None, None, None);
    let essay = planned
        .iter()
        .find(|item| item["id"] == "essay")
        .expect("the essay");
    assert_eq!(essay["start"], "16:00");
    assert_eq!(essay["days"], json!([1]));
}

#[test]
fn test_apply_plan_saves_both_halves_of_a_split() {
    let blocks = [json!({
        "id": "essay",
        "title": "Essay",
        "kind": "flexible",
        "days": [4, 5],
        "duration_min": 120,
        "course": "English",
    })];
    let trace = json!({
        "placed": [
            {"id": "essay", "days": [4], "start": "16:00", "duration_min": 60},
            {"id": "essay~2", "days": [5], "start": "10:00", "duration_min": 60},
        ],
        "unplaced": [],
    });
    let planned = apply_plan(&blocks, Some(&trace), None, None, None);
    let saved: Vec<_> = planned
        .iter()
        .map(|item| {
            (
                item["id"].as_str().unwrap().to_string(),
                item["duration_min"].as_i64().unwrap(),
                item.get("start")
                    .and_then(Value::as_str)
                    .map(str::to_string),
                item["days"].clone(),
                item["course"].as_str().unwrap().to_string(),
            )
        })
        .collect();
    assert_eq!(
        saved,
        vec![
            (
                "essay".into(),
                60,
                Some("16:00".into()),
                json!([4]),
                "English".into()
            ),
            (
                "essay~2".into(),
                60,
                Some("10:00".into()),
                json!([5]),
                "English".into()
            ),
        ]
    );
}

#[test]
fn test_apply_plan_does_not_store_the_full_task_in_a_one_hour_gap() {
    // Friday 16:00–17:00 is free and school occupies 17:00–18:00. Only one 60-minute
    // half fits. Saving the original 120 there overlaps school.
    let blocks = [
        json!({
            "id": "school", "title": "School", "kind": "locked", "days": [4],
            "start": "17:00", "duration_min": 60,
        }),
        json!({
            "id": "essay", "title": "Essay", "kind": "flexible", "days": [4, 5],
            "duration_min": 120, "course": "English",
        }),
    ];
    let trace = json!({
        "placed": [
            {"id": "school", "kind": "locked", "days": [4], "start": "17:00", "duration_min": 60},
            {"id": "essay", "days": [4], "start": "16:00", "duration_min": 60},
        ],
        "unplaced": [{"id": "essay~2", "days": [4, 5], "duration_min": 60}],
    });
    let planned = apply_plan(&blocks, Some(&trace), None, None, None);
    let (settled, lost) = settle_placements(&planned, &Map::new(), PLAN_WEEK, &[]);
    let essay = settled
        .iter()
        .find(|item| item["id"] == "essay")
        .expect("essay");
    assert_eq!(
        (
            essay["duration_min"].as_i64(),
            essay.get("start").and_then(Value::as_str)
        ),
        (Some(60), Some("16:00"))
    );
    let half = settled
        .iter()
        .find(|item| item["id"] == "essay~2")
        .expect("unplaced half");
    assert_eq!(half["duration_min"], 60);
    assert!(half.get("start").is_none());
    assert_eq!(half["course"], "English");
    assert!(lost.is_empty());
}

#[test]
fn test_apply_plan_clears_a_start_the_solver_could_not_keep() {
    let blocks = [
        json!({"id": "essay", "kind": "flexible", "days": [0], "start": "16:00", "duration_min": 60}),
    ];
    let out = apply_plan(
        &blocks,
        Some(&json!({"placed": [], "unplaced": [{"id": "essay"}]})),
        None,
        None,
        None,
    );
    assert!(out[0].get("start").is_none());
}

// A planned week to change: school Monday to Friday until 15:15, Math and English after it on
// Monday, Reading on Saturday. The week of 2026-09-28 starts on a Monday.
const PLAN_WEEK: &str = "2026-09-28";

fn plan_homework() -> Map<String, Value> {
    object(json!({
        "math": {"id": "math", "title": "Math worksheet", "due": "2026-09-28T21:00"},
        "eng": {"id": "eng", "title": "English essay", "due": "2026-09-29T21:00"},
        "read": {"id": "read", "title": "Reading", "due": "2026-10-04T21:00"},
    }))
}

fn planned_week() -> Vec<Value> {
    let session = |block_id: &str, title: &str, minutes: i64, day: i64, start: &str| {
        json!({
            "id": format!("s-{block_id}"),
            "title": title,
            "kind": "flexible",
            "duration_min": minutes,
            "days": [day],
            "start": start,
            "assignment_id": block_id,
        })
    };
    let school = json!({
        "id": "school",
        "title": "School",
        "kind": "locked",
        "duration_min": 435,
        "days": [0, 1, 2, 3, 4],
        "start": "08:00",
    });
    vec![
        school,
        session("math", "Math worksheet", 30, 0, "15:15"),
        session("eng", "English essay", 90, 0, "15:45"),
        session("read", "Reading", 60, 5, "12:00"),
    ]
}

fn game(start: &str) -> Value {
    json!({"id": "game", "title": "Game", "kind": "locked", "duration_min": 120, "days": [5], "start": start})
}

type Times = BTreeMap<String, (Vec<i64>, Option<String>)>;

fn times(blocks: &[Value]) -> Times {
    blocks
        .iter()
        .map(|block| {
            let days = block["days"]
                .as_array()
                .expect("days")
                .iter()
                .map(|day| day.as_i64().expect("day"))
                .collect();
            let start = block
                .get("start")
                .and_then(Value::as_str)
                .map(str::to_string);
            (block["id"].as_str().expect("id").to_string(), (days, start))
        })
        .collect()
}

fn at(days: &[i64], start: Option<&str>) -> (Vec<i64>, Option<String>) {
    (days.to_vec(), start.map(str::to_string))
}

#[test]
fn test_a_saturday_event_elsewhere_moves_no_homework() {
    let mut week = planned_week();
    week.push(game("15:00"));
    let (settled, lost) = settle_placements(&week, &plan_homework(), PLAN_WEEK, &[]);
    assert_eq!(lost, Vec::<Value>::new());
    assert_eq!(times(&settled), times(&week));
}

#[test]
fn test_a_saturday_event_over_reading_takes_only_readings_time() {
    let mut week = planned_week();
    week.push(game("11:30"));
    let (settled, lost) = settle_placements(&week, &plan_homework(), PLAN_WEEK, &[]);
    let messages: Vec<&str> = lost.iter().map(message_of).collect();
    assert_eq!(
        messages,
        ["Reading no longer fits Saturday at 12:00: Game is there now."]
    );
    let after = times(&settled);
    // Every day up to Sunday's deadline is open to it again; Monday's homework has not moved.
    assert_eq!(after["s-read"], at(&[0, 1, 2, 3, 4, 5, 6], None));
    assert_eq!(after["s-math"], at(&[0], Some("15:15")));
    assert_eq!(after["s-eng"], at(&[0], Some("15:45")));
}

#[test]
fn test_a_deadline_moved_earlier_takes_the_time_away_and_says_why() {
    let mut homework = plan_homework();
    homework.insert(
        "eng".into(),
        with(homework["eng"].clone(), json!({"due": "2026-09-28T16:00"})),
    );
    let (settled, lost) = settle_placements(&planned_week(), &homework, PLAN_WEEK, &[]);
    let messages: Vec<&str> = lost.iter().map(message_of).collect();
    assert_eq!(
        messages,
        ["English essay no longer fits Monday at 15:45: that's after it's due."]
    );
    assert_eq!(times(&settled)["s-eng"], at(&[0], None));
    assert_eq!(times(&settled)["s-math"], at(&[0], Some("15:15")));
}

#[test]
fn test_homework_moved_onto_other_homework_pushes_the_other_one_out() {
    let mut week = planned_week();
    week[1] = with(week[1].clone(), json!({"start": "16:00"}));
    let (settled, lost) =
        settle_placements(&week, &plan_homework(), PLAN_WEEK, &["s-math".to_string()]);
    let messages: Vec<&str> = lost.iter().map(message_of).collect();
    assert_eq!(
        messages,
        ["English essay no longer fits Monday at 15:45: Math worksheet is there now."]
    );
    assert_eq!(times(&settled)["s-math"], at(&[0], Some("16:00")));
}

#[test]
fn test_a_missed_school_day_frees_time_rather_than_taking_any() {
    let mut week = planned_week();
    week[0] = with(week[0].clone(), json!({"missed_days": [0]}));
    week[1] = with(week[1].clone(), json!({"start": "09:00"}));
    let (_settled, lost) = settle_placements(&week, &plan_homework(), PLAN_WEEK, &[]);
    assert_eq!(lost, Vec::<Value>::new());
}

#[test]
fn test_planning_holds_planned_homework_in_place_and_places_the_rest() {
    let mut week = planned_week();
    week[3] = with(week[3].clone(), json!({"days": [5, 6]}));
    week[3]
        .as_object_mut()
        .expect("a block")
        .shift_remove("start");
    let (payload, targets) = solve_request(&week, &plan_homework(), PLAN_WEEK, false, None, None);
    assert_eq!(targets, ["s-read"]);
    let held: BTreeMap<&str, &Value> = payload
        .iter()
        .map(|block| (block["id"].as_str().expect("id"), block))
        .collect();
    assert_eq!(
        *held["s-math"],
        json!({
            "id": "s-math",
            "title": "Math worksheet",
            "kind": "locked",
            "duration_min": 30,
            "days": [0],
            "start": "15:15",
        })
    );
    assert_eq!(held["s-read"]["kind"], "flexible");
    assert_eq!(held["s-read"]["days"], json!([5, 6]));
}

#[test]
fn test_replanning_everything_reopens_every_day_up_to_each_deadline() {
    let (payload, targets) = solve_request(
        &planned_week(),
        &plan_homework(),
        PLAN_WEEK,
        true,
        None,
        None,
    );
    assert_eq!(
        targets.into_iter().collect::<BTreeSet<_>>(),
        ids(&["s-math", "s-eng", "s-read"])
    );
    let sent: BTreeMap<&str, &Value> = payload
        .iter()
        .map(|block| (block["id"].as_str().expect("id"), block))
        .collect();
    let english = sent["s-eng"];
    assert_eq!(english["kind"], "flexible");
    assert_eq!(english["days"], json!([0, 1]));
    assert!(english.get("start").is_none());
    assert_eq!(sent["s-math"]["days"], json!([0]));
}

#[test]
fn test_finding_a_new_time_places_only_the_named_work() {
    let mut week = planned_week();
    week.push(json!({"id": "s-new", "title": "Lab report", "kind": "flexible", "duration_min": 60, "days": [2]}));
    let only = ["s-eng".to_string()];
    let (payload, targets) =
        solve_request(&week, &plan_homework(), PLAN_WEEK, false, Some(&only), None);
    assert_eq!(targets, ["s-eng"]);
    let sent: BTreeMap<&str, &Value> = payload
        .iter()
        .map(|block| (block["id"].as_str().expect("id"), block))
        .collect();
    assert!(!sent.contains_key("s-new"));
    assert_eq!(sent["s-math"]["kind"], "locked");
}

#[test]
fn test_a_plan_for_part_of_the_week_changes_only_that_part() {
    let trace = json!({
        "placed": [{"id": "s-eng", "kind": "flexible", "days": [1], "start": "15:15"}],
        "unplaced": [{"id": "s-read"}],
    });
    let targets: HashSet<String> = ["s-eng", "s-read"]
        .iter()
        .map(|id| (*id).to_string())
        .collect();
    let out = apply_plan(
        &planned_week(),
        Some(&trace),
        Some(&targets),
        Some(&plan_homework()),
        Some(PLAN_WEEK),
    );
    let after = times(&out);
    assert_eq!(after["s-eng"], at(&[1], Some("15:15")));
    assert_eq!(after["s-read"], at(&[0, 1, 2, 3, 4, 5, 6], None));
    assert_eq!(after["s-math"], at(&[0], Some("15:15")));
}

#[test]
fn test_a_plan_never_rewrites_a_fixed_block() {
    // The solver lists a fixed block with its missed days left out. Copying that list back made
    // Monday a missed day of a block that no longer ran on Monday, and the week stopped saving.
    let school = with(planned_week()[0].clone(), json!({"missed_days": [0]}));
    let trace = json!({
        "placed": [with(school.clone(), json!({"days": [1, 2, 3, 4], "missed_days": []}))],
        "unplaced": [],
    });
    assert_eq!(
        apply_plan(
            std::slice::from_ref(&school),
            Some(&trace),
            None,
            None,
            None
        ),
        [school]
    );
}

fn pinned_week() -> (Vec<Value>, Map<String, Value>) {
    let mine = json!({
        "id": "mine",
        "title": "Essay",
        "kind": "flexible",
        "duration_min": 60,
        "days": [3],
        "start": "16:00",
        "assignment_id": "essay",
        "pinned": true,
    });
    let planned = with(
        mine.clone(),
        json!({"id": "other", "title": "Math", "start": "18:00", "assignment_id": "math", "pinned": false}),
    );
    let assignments = object(json!({
        "essay": {"id": "essay", "due": "2026-09-20T23:59"},
        "math": {"id": "math", "due": "2026-09-20T23:59"},
    }));
    (vec![mine, planned], assignments)
}

#[test]
fn test_replan_all_leaves_homework_placed_by_hand_where_it_is() {
    let (blocks, assignments) = pinned_week();
    let (payload, targets) = solve_request(&blocks, &assignments, "2026-09-14", true, None, None);
    assert_eq!(targets, ["other"]);
    let held = payload
        .iter()
        .find(|block| block["id"] == "mine")
        .expect("mine");
    assert_eq!(held["kind"], "locked");
    assert_eq!(held["start"], "16:00");
    assert_eq!(held["days"], json!([3]));
}

#[test]
fn test_homework_placed_by_hand_stays_beside_a_fixed_block_and_planned_homework_gives_way() {
    // Two at one time is allowed, as in Daily Scheduler, when the student chose it: the essay was put
    // at 16:00 by hand. Math was only put at 18:00 by the planner, so it makes way for Band.
    let (blocks, assignments) = pinned_week();
    let school = json!({
        "id": "school",
        "title": "School",
        "kind": "locked",
        "duration_min": 120,
        "days": [3],
        "start": "15:30",
    });
    let band = with(
        school.clone(),
        json!({"id": "band", "title": "Band", "duration_min": 60, "start": "18:00"}),
    );
    let mut week = blocks;
    week.extend([school, band]);
    let (settled, lost) = settle_placements(&week, &assignments, "2026-09-14", &[]);
    let mine = settled
        .iter()
        .find(|block| block["id"] == "mine")
        .expect("mine");
    assert_eq!(mine["start"], "16:00");
    assert_eq!(mine["pinned"], json!(true));
    let lost_ids: Vec<&Value> = lost.iter().map(|note| &note["block_id"]).collect();
    assert_eq!(lost_ids, ["other"]);
    assert!(message_of(&lost[0]).contains("Band is there now"));
}

#[test]
fn test_a_pin_goes_when_its_time_does() {
    // The server refuses a pin with no time, so a left-over pin would stop every save. Past its due
    // date a hand-placed session still loses its time, and its pin with it.
    let (blocks, mut assignments) = pinned_week();
    assignments.insert(
        "essay".into(),
        json!({"id": "essay", "due": "2026-09-16T23:59"}),
    );
    let (settled, lost) = settle_placements(&blocks, &assignments, "2026-09-14", &[]);
    let mine = settled
        .iter()
        .find(|block| block["id"] == "mine")
        .expect("mine");
    let lost_ids: Vec<&Value> = lost.iter().map(|note| &note["block_id"]).collect();
    assert_eq!(lost_ids, ["mine"]);
    assert!(
        mine.get("start").is_none() && mine.get("pinned").is_none(),
        "{mine}"
    );
    let unplaced = with(
        blocks[0].clone(),
        json!({"start": null, "days": [0, 1, 2, 3]}),
    );
    assert!(clear_stale_pins(&[unplaced])[0].get("pinned").is_none());
    assert_eq!(clear_stale_pins(&blocks[..1])[0]["pinned"], json!(true));
}

#[test]
fn test_settle_keeps_a_hand_placed_night_block() {
    let night = json!({
        "id": "s-essay",
        "title": "Essay",
        "kind": "flexible",
        "duration_min": 60,
        "days": [0],
        "start": "03:00",
        "pinned": true,
        "assignment_id": "essay",
    });
    let homework =
        object(json!({"essay": {"id": "essay", "title": "Essay", "due": "2026-09-15T23:59"}}));
    let (settled, lost) = settle_placements(&[night], &homework, "2026-09-14", &[]);
    assert_eq!(lost, Vec::<Value>::new());
    let kept = settled
        .iter()
        .find(|block| block["id"] == "s-essay")
        .expect("kept");
    assert_eq!(kept["start"], "03:00");
    assert_eq!(kept["pinned"], json!(true));
}

#[test]
fn test_planning_an_old_week_still_asks_the_solver_for_unplaced_homework() {
    let week = [
        json!({
            "id": "school",
            "title": "School",
            "kind": "locked",
            "duration_min": 390,
            "days": [0, 1, 2, 3, 4],
            "start": "08:00",
        }),
        json!({
            "id": "s-essay",
            "title": "Essay",
            "kind": "flexible",
            "duration_min": 60,
            "days": [0, 1],
            "assignment_id": "essay",
        }),
    ];
    let homework =
        object(json!({"essay": {"id": "essay", "title": "Essay", "due": "2026-09-16T23:59"}}));
    let (payload, targets) = solve_request(&week, &homework, "2026-09-14", false, None, None);
    assert_eq!(targets, ["s-essay"]);
    let held: BTreeMap<&str, &Value> = payload
        .iter()
        .map(|block| (block["id"].as_str().expect("id"), block))
        .collect();
    assert_eq!(held["school"]["start"], "08:00");
    assert_eq!(held["s-essay"]["kind"], "flexible");
    assert!(held["s-essay"].get("start").is_none());
}

fn title(week: &str, view: &str, short: bool, day: Option<&str>, today: &str) -> String {
    planner_title(week, None, None, view, short, day, &mut || {
        Ok(today.to_string())
    })
    .expect("title")
}

#[test]
fn test_the_planner_title_follows_the_one_date_format() {
    let week = "2026-09-28";
    assert_eq!(
        title(week, "week", false, None, "2026-10-09"),
        "28 Sep – 4 Oct"
    );
    assert_eq!(
        title(week, "day", false, Some("2026-10-01"), "2026-10-09"),
        "Thursday 1 October"
    );
    assert_eq!(
        title(week, "day", true, Some("2026-10-01"), "2026-10-09"),
        "Thu 1 Oct"
    );
    assert_eq!(
        title(week, "day", false, Some("2027-01-08"), "2026-10-09"),
        "Friday 8 January 2027"
    );
    assert_eq!(
        title(week, "myday", false, None, "2026-10-09"),
        "Friday 9 October"
    );
    assert_eq!(
        title(week, "month", false, Some("2026-10-01"), "2026-10-09"),
        "October 2026"
    );
    assert_eq!(
        title(week, "month", true, Some("2026-10-01"), "2026-10-09"),
        "Oct 2026"
    );
}

#[test]
fn test_a_week_label_names_the_week_by_its_range_not_its_iso_date() {
    let today = chrono::NaiveDate::from_ymd_opt(2026, 10, 9).expect("a date");
    assert_eq!(
        week_label("2026-09-28", today).expect("label"),
        "Week of 28 Sep – 4 Oct"
    );
}

// Minutes that do not fill a quarter hour. A homework's time is counted in minutes everywhere; the
// only rounding is in `open_rest_sessions`, where the planner decides what it can place on its grid.

fn history(unplanned: i64) -> Value {
    with(
        essay(),
        json!({"id": "history", "title": "History essay", "estimate_min": 60,
               "unplanned_min": unplanned, "due": "2026-09-13T23:59"}),
    )
}

fn session(id: &str, minutes: i64, start: Option<&str>) -> Value {
    let mut block = json!({
        "id": id, "assignment_id": "history", "title": "History essay", "kind": "flexible",
        "duration_min": minutes, "days": [3], "completed": false,
    });
    if let Some(start) = start {
        block["start"] = json!(start);
    }
    block
}

fn still_needed(assignment: &Value, blocks: &[Value], committed: &[Value]) -> Vec<Value> {
    planning::time_still_needed_since(
        &object(json!({"history": assignment})),
        blocks,
        "2026-09-07",
        committed,
    )
    .expect("needed")
}

fn needed_in_parts(assignment: &Value, blocks: &[Value], committed: &[Value]) -> Vec<Value> {
    planning::time_still_needed_parts(
        &object(json!({"history": assignment})),
        blocks,
        "2026-09-07",
        committed,
    )
    .expect("needed")
}

#[test]
fn test_ten_minutes_with_no_session_are_still_needed_in_minutes() {
    // 60 min estimate, one session cut by hand to 5, Plan placed a 45 min rest: 60 - 5 - 45 = 10.
    // The server's number was read before the plan (60 - 5 = 55); the 45 min session is new.
    let committed = [session("cut", 5, Some("18:45"))];
    let blocks = [
        session("cut", 5, Some("18:45")),
        session("rest", 45, Some("19:00")),
    ];
    let needed = still_needed(&history(55), &blocks, &committed);
    assert_eq!(needed.len(), 1);
    assert_eq!(needed[0]["minutes"], 10);
    let parts = needed_in_parts(&history(55), &blocks, &committed);
    assert_eq!(
        (
            parts[0]["minutes"].as_i64(),
            parts[0]["waiting_min"].as_i64(),
            parts[0]["uncovered_min"].as_i64()
        ),
        (Some(10), Some(0), Some(10))
    );
}

#[test]
fn test_a_plan_that_gave_every_minute_a_time_leaves_nothing_needed() {
    // The 15 minute step: a session cut to 15, a 45 min rest placed: 60 - 15 - 45 = 0. The server's
    // number (45) was read before the plan and must not be counted again.
    let committed = [session("cut", 15, Some("18:45"))];
    let blocks = [
        session("cut", 15, Some("18:45")),
        session("rest", 45, Some("19:00")),
    ];
    assert_eq!(
        still_needed(&history(45), &blocks, &committed),
        Vec::<Value>::new()
    );
}

#[test]
fn test_a_waiting_session_and_a_remainder_add_up() {
    // Cut to 5, the 45 min rest found no room (waiting), and 10 more minutes have no session: 55.
    let committed = [session("cut", 5, Some("18:45"))];
    let blocks = [session("cut", 5, Some("18:45")), session("rest", 45, None)];
    let parts = needed_in_parts(&history(55), &blocks, &committed);
    assert_eq!(
        (
            parts[0]["minutes"].as_i64(),
            parts[0]["waiting_min"].as_i64(),
            parts[0]["uncovered_min"].as_i64()
        ),
        (Some(55), Some(45), Some(10))
    );
}

#[test]
fn test_a_whole_waiting_session_counts_as_it_did() {
    let blocks = [session("all", 60, None)];
    let needed = still_needed(&history(0), &blocks, &blocks);
    assert_eq!(needed[0]["minutes"], 60);
}

#[test]
fn test_ten_minutes_left_by_a_fifty_minute_session_are_not_dropped() {
    // c = 50: 60 - 50 = 10. No session can be made for it (under a quarter hour), and it stays counted.
    let blocks = [session("cut", 50, Some("18:45"))];
    assert_eq!(
        still_needed(&history(10), &blocks, &blocks)[0]["minutes"],
        10
    );
}

#[test]
fn test_the_rest_session_is_the_one_place_that_rounds_down() {
    let assignment = history(55);
    let made = planning::open_rest_sessions(
        &[],
        &object(json!({"history": assignment})),
        "2026-09-07",
        &[],
    )
    .expect("sessions");
    assert_eq!(made.len(), 1);
    assert_eq!(made[0]["duration_min"], 45);
    let small = planning::open_rest_sessions(
        &[],
        &object(json!({"history": history(10)})),
        "2026-09-07",
        &[],
    )
    .expect("sessions");
    assert!(small.is_empty());
}

#[test]
fn test_overdue_homework_with_minutes_left_under_a_quarter_hour_is_listed() {
    // 30 min estimate and a 25 min timer: 5 min left. 45 and 25: 20 left, not 15.
    // The server's unplanned count is what no session holds: here all that focus time did not do.
    for (estimate, expected) in [(30, 5), (45, 20)] {
        let assignment = with(
            essay(),
            json!({"estimate_min": estimate, "focus_minutes": 25, "unplanned_min": expected, "due": "2026-10-16"}),
        );
        let items = clipboard::left_over_items(
            &json!({"essay": assignment}),
            &json!([]),
            "2026-10-12",
            "2026-10-17T10:00",
            &json!([]),
            &json!([]),
        )
        .unwrap();
        assert_eq!(items.len(), 1);
        assert_eq!(items[0]["remaining_min"], expected);
    }
}

#[test]
fn test_a_paste_that_cannot_fit_says_how_many_minutes_are_left() {
    let assignment = essay();
    let session = json!({
        "id": "sess", "assignment_id": "essay", "title": "Essay", "kind": "flexible",
        "duration_min": 60, "days": [1],
    });
    let item = |group: &str| json!({"block": session, "source_day": 1, "scope": "occurrence", "group_id": group});
    let paste = |items: &[Value], left: i64| {
        proposals_from_clipboard(
            items,
            "day",
            "2026-09-07",
            3,
            None,
            &object(json!({"essay": assignment})),
            &object(json!({"essay": left})),
        )
    };
    // 20 minutes left: the copy is cut to the 15 that fit, and the other 5 are named, not "none".
    let rows = paste(&[item("g1"), item("g2")], 20);
    assert_eq!(rows[0]["checked"], json!(true));
    assert_eq!(rows[0]["block"]["duration_min"], 15);
    assert_eq!(rows[1]["checked"], json!(false));
    assert_eq!(
        rows[1]["invalid"],
        "Only 5 min of this homework is left to plan, and a pasted session needs at least 15."
    );
    // Nothing left at all keeps its sentence.
    assert_eq!(
        paste(&[item("g1")], 0)[0]["invalid"],
        "No unplanned time remains for this homework."
    );
    // A copy of a 5 minute session is refused for its own length, not for lack of time.
    let short = json!({
        "id": "short", "assignment_id": "essay", "title": "Essay", "kind": "flexible",
        "duration_min": 5, "days": [1],
    });
    let rows = proposals_from_clipboard(
        &[json!({"block": short, "source_day": 1, "scope": "occurrence", "group_id": "g1"})],
        "day",
        "2026-09-07",
        3,
        None,
        &object(json!({"essay": assignment})),
        &object(json!({"essay": 90})),
    );
    assert_eq!(rows[0]["checked"], json!(false));
    assert_eq!(
        rows[0]["invalid"],
        "A pasted homework session needs at least 15 min, and this one is 5 min."
    );
}

fn uncovered(assignment: &Value, blocks: &[Value], committed: &[Value]) -> i64 {
    planning::uncovered_homework_minutes(assignment, &json!(blocks), &json!(committed))
        .expect("uncovered")
}

#[test]
fn test_minutes_no_session_holds_never_go_below_zero() {
    // The server's number is 0 and a 30 min session is new: 0 + 0 - 30 is -30 without the floor at 0.
    let blocks = [session("extra", 30, Some("18:45"))];
    assert_eq!(uncovered(&history(0), &blocks, &[]), 0);
    assert!(still_needed(&history(0), &blocks, &[]).is_empty());
}

#[test]
fn test_an_unsaved_cut_to_over_planned_homework_is_counted_from_the_estimate() {
    // 60 min estimate with 45 + 45 = 90 saved. The server floors its number at 0, so it cannot say how
    // far over 60 the saved sessions go; the estimate bounds it. Cut one session 45 -> 30, unsaved:
    // 90 -> 75 minutes held, still over 60, so nothing is missing (the old sum said 0 + 90 - 75 = 15).
    let saved = [
        session("a", 45, Some("18:45")),
        session("b", 45, Some("20:00")),
    ];
    let cut = [
        session("a", 45, Some("18:45")),
        session("b", 30, Some("20:00")),
    ];
    assert_eq!(uncovered(&history(0), &cut, &saved), 0);
    assert!(still_needed(&history(0), &cut, &saved).is_empty());
    // Cut that second session to 5 instead: 45 + 5 = 50 held, 60 - 50 = 10 have no session.
    let short = [
        session("a", 45, Some("18:45")),
        session("b", 5, Some("20:00")),
    ];
    assert_eq!(uncovered(&history(0), &short, &saved), 10);
    assert_eq!(still_needed(&history(0), &short, &saved)[0]["minutes"], 10);
}

#[test]
fn test_a_server_number_from_before_a_focus_timer_is_bounded_by_the_estimate() {
    // 60 min estimate, a 25 min timer just credited here, the server's number (60) not yet re-read:
    // 60 - 25 = 35 have no session. With a 30 min session held: 5.
    let timed = with(history(60), json!({"focus_minutes": 25}));
    assert_eq!(uncovered(&timed, &[], &[]), 35);
    let held = [session("one", 30, Some("18:45"))];
    assert_eq!(uncovered(&timed, &held, &held), 5);
}

fn counts_of(assignments: Value, blocks: &[Value], committed: &[Value]) -> (i64, i64) {
    planning::plan_open_counts(&object(assignments), blocks, "2026-09-07", committed)
        .expect("counts")
}

#[test]
fn test_homework_with_a_waiting_session_is_open_even_with_minutes_no_session_holds() {
    // Poster: 600 min, one session cut to 5, the 585 min rest found no room: a session waits (open) and
    // 10 min more have no session, so it is named by its minutes rather than counted as "waiting".
    let poster = with(
        history(595),
        json!({"id": "poster", "title": "Science fair poster", "estimate_min": 600}),
    );
    let cut = |id: &str, minutes: i64, start: Option<&str>| {
        with(
            session(id, minutes, start),
            json!({"assignment_id": "poster"}),
        )
    };
    let committed = [cut("cut", 5, Some("18:45"))];
    let blocks = [cut("cut", 5, Some("18:45")), cut("rest", 585, None)];
    assert_eq!(
        counts_of(json!({"poster": poster}), &blocks, &committed),
        (1, 0)
    );
    // A homework whose only trouble is a waiting session is open and counted as waiting.
    let waiting = [session("all", 60, None)];
    assert_eq!(
        counts_of(json!({"history": history(0)}), &waiting, &waiting),
        (1, 1)
    );
    // Minutes with no session and nothing waiting: not open (Plan tried nothing it could not place).
    let kept = [session("cut", 5, Some("18:45"))];
    assert_eq!(
        counts_of(json!({"history": history(55)}), &kept, &kept),
        (0, 0)
    );
}

#[test]
fn test_minutes_no_session_holds_count_what_other_weeks_hold() {
    let at = |unplanned: i64, planned: i64, extra: Value| {
        with(
            with(history(unplanned), json!({"planned_min": planned})),
            extra,
        )
    };
    // 45 here + 45 next week on 60: server 0, planned 90. Cut here 45 -> 30 unsaved: 75 held, 0 missing.
    let saved = [session("a", 45, Some("18:45"))];
    let cut = [session("a", 30, Some("18:45"))];
    assert_eq!(uncovered(&at(0, 90, json!({})), &cut, &saved), 0);
    // Same, cut to 5: 50 held, 10 missing.
    assert_eq!(
        uncovered(
            &at(0, 90, json!({})),
            &[session("a", 5, Some("18:45"))],
            &saved
        ),
        10
    );
    let alone = [session("a", 5, Some("18:45"))];
    // No other week (planned 45): cut to 5 leaves 55 missing; to 30 leaves 30.
    assert_eq!(uncovered(&at(15, 45, json!({})), &alone, &saved), 55);
    assert_eq!(uncovered(&at(15, 45, json!({})), &cut, &saved), 30);
    // 30 here + 30 next week, estimate put back from 90 to 60 by Undo while the numbers read at 90 are held
    // (server 30, planned 60): 0 missing. At 90 itself: 30 missing.
    let thirty = [session("a", 30, Some("18:45"))];
    assert_eq!(uncovered(&at(30, 60, json!({})), &thirty, &thirty), 0);
    assert_eq!(
        uncovered(&at(30, 60, json!({"estimate_min": 90})), &thirty, &thirty),
        30
    );
    // A 25 minute timer credited since the read, 15 here + 30 next week: 60 - 25 - 45 < 0, nothing missing;
    // with 10 next week: 60 - 25 - 25 = 10.
    let fifteen = [session("a", 15, Some("18:45"))];
    assert_eq!(
        uncovered(
            &at(15, 45, json!({"focus_minutes": 25})),
            &fifteen,
            &fifteen
        ),
        0
    );
    assert_eq!(
        uncovered(
            &at(35, 25, json!({"focus_minutes": 25})),
            &fifteen,
            &fifteen
        ),
        10
    );
}

#[test]
fn running_late_works_in_a_week_on_screen_from_wednesday_that_holds_today() {
    // Wednesday 16 to Tuesday 22 September 2026 holds Tuesday 22, not Wednesday 23.
    assert_eq!(
        running_late_refusal("2026-09-16", "2026-09-22", false, false, 0),
        None
    );
    assert!(running_late_refusal("2026-09-16", "2026-09-23", false, false, 0).is_some());
    assert!(running_late_refusal("2026-09-16", "2026-09-15", false, false, 0).is_some());
}
