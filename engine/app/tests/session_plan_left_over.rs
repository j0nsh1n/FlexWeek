//! J36: "Plan into this week" places the overdue and left-over homework and then plans the rest of the
//! week as an ordinary Plan does. These run the real pieces end to end: the unfinished list, the
//! preparation, the planner behind `/api/solve` and the answer, against a scratch database.

use flexweek_app::session::plan::{
    PlanAnswerInput, PlanClock, PlanInput, PlanPreparation, apply_plan_answer, prepare_plan,
};
use flexweek_app::session::unfinished::{
    ClockNow, UnfinishedInput, UnfinishedPlan, UnfinishedPlanInput, plan_unfinished,
    unfinished_items,
};
use flexweek_service::homework_saves::save_homework;
use flexweek_service::plans::{Stopwatch, plan};
use flexweek_service::preferences::{read_preferences, write_preferences};
use flexweek_testkit::TestDb;
use serde_json::{Map, Value, json};

const WEEK: &str = "2026-09-21"; // Monday
const TODAY: &str = "2026-09-21";

/// What the server saved for one homework, and what the window holds for it.
fn homework(id: &str, title: &str, due: &str, estimate_min: i64) -> Value {
    json!({
        "id": id, "title": title, "course": null, "category": null, "priority": 3, "energy": "medium",
        "spotify_url": null, "due": due, "estimate_min": estimate_min, "focus_minutes": 0,
        "focus_sessions": 0, "completed": false, "completed_at": null, "revision": 0,
    })
}

fn as_held(mut body: Value) -> Value {
    let estimate = body["estimate_min"].clone();
    body["planned_min"] = json!(0);
    body["unplanned_min"] = estimate;
    body["done_min"] = json!(0);
    body["session_weeks"] = json!([]);
    body["spread"] = json!("one");
    body
}

/// Monday 15:00. Study hours Monday to Friday 15:30 to 17:00. Monday's overdue essay, then a Tuesday and a
/// Wednesday homework, none with a session yet.
struct Scene {
    db: TestDb,
    user: i64,
    assignments: Map<String, Value>,
    prefs: Value,
}

fn scene(name: &str) -> Scene {
    let db = TestDb::new(name);
    let user = db.account("ana");
    let mut prefs = read_preferences(&db.path, user).unwrap();
    prefs["work_windows"] = json!([{ "days": [0, 1, 2, 3, 4], "start": "15:30", "end": "17:00" }]);
    write_preferences(&db.path, user, &prefs).unwrap();
    let prefs = read_preferences(&db.path, user).unwrap();
    let mut assignments = Map::new();
    for body in [
        homework("late", "Monday essay", "2026-09-21T09:00", 30),
        homework("tue", "Tuesday sheet", "2026-09-22T23:59", 30),
        homework("wed", "Wednesday sheet", "2026-09-23T23:59", 30),
    ] {
        let id = body["id"].as_str().unwrap().to_string();
        save_homework(&db.path, user, &id, &body).unwrap();
        assignments.insert(id, as_held(body));
    }
    Scene {
        db,
        user,
        assignments,
        prefs,
    }
}

fn clock() -> PlanClock<'static> {
    PlanClock {
        today_iso: TODAY,
        hour: 15,
        minute: 0,
        second: 0,
        microsecond: 0,
    }
}

fn unfinished(scene: &Scene, blocks: &[Value]) -> Vec<Value> {
    unfinished_items(UnfinishedInput {
        week_start: WEEK,
        first_weekday: 0,
        blocks,
        assignments: &scene.assignments,
        assignments_basis: blocks,
        saved_weeks: &[],
        stored_parts: &[],
        now: ClockNow::at(TODAY, 15, 0),
    })
    .unwrap()
}

/// "Plan into this week" as the window runs it: prepare the left-over sessions, then solve. `rest` says
/// whether the rest of the week is planned too.
fn plan_into_this_week(scene: &Scene, held: &[Value], rest: bool) -> Vec<Value> {
    let items = unfinished(scene, held);
    let ids: Vec<String> = items
        .iter()
        .map(|item| item["id"].as_str().unwrap().to_string())
        .collect();
    let mut fresh = (1..).map(|n| format!("fresh-{n}"));
    let UnfinishedPlan::Ready {
        blocks,
        made,
        ordinary_targets,
        overdue_targets,
    } = plan_unfinished(
        UnfinishedPlanInput {
            week_start: WEEK,
            blocks: held,
            assignments: &scene.assignments,
            assignments_basis: held,
            assignment_ids: &ids,
            now: ClockNow::at(TODAY, 15, 0),
        },
        &mut fresh,
    )
    .unwrap()
    else {
        panic!("nothing prepared");
    };
    let only: Vec<String> = ordinary_targets
        .iter()
        .chain(&overdue_targets)
        .cloned()
        .collect();
    let prepared_weeks = Map::new();
    let split_whole: Vec<String> = Vec::new();
    let saved_weeks: Vec<String> = Vec::new();
    let PlanPreparation::Ready {
        body,
        targets,
        shares,
        week,
        ..
    } = prepare_plan(PlanInput {
        planning: false,
        conflict: false,
        pending_save: false,
        week_start: WEEK,
        blocks: &blocks,
        assignments: &scene.assignments,
        assignments_basis: held,
        preferences: Some(&scene.prefs),
        saved_weeks: &saved_weeks,
        split_whole: &split_whole,
        clock: clock(),
        everything: false,
        only: Some(&only),
        earliest_first: false,
        prepared_weeks: Some(&prepared_weeks),
        overdue: Some(&overdue_targets),
        with_rest: rest,
    })
    .unwrap()
    else {
        panic!("nothing to solve");
    };
    let start_clock = || -> Stopwatch { Box::new(|| 0.0) };
    let trace = plan(&scene.db.path, scene.user, &body, &start_clock).unwrap();
    let needs_time = Map::new();
    let mut chunk = (1..).map(|n| format!("chunk-{n}"));
    apply_plan_answer(
        PlanAnswerInput {
            original_blocks: &blocks,
            source_week: &week,
            trace: &trace,
            targets: &targets,
            assignments: &scene.assignments,
            assignments_basis: held,
            week_start: WEEK,
            preferences: Some(&scene.prefs),
            shares: &shares,
            needs_time: &needs_time,
            clock: clock(),
            earliest_first: false,
            overdue: Some(&overdue_targets),
            new_left: Some(&made),
        },
        || chunk.next().unwrap(),
    )
    .unwrap()
    .blocks
}

fn placed_ids(blocks: &[Value]) -> Vec<String> {
    let mut ids: Vec<String> = blocks
        .iter()
        .filter(|block| block.get("start").is_some_and(|start| !start.is_null()))
        .filter_map(|block| block["assignment_id"].as_str().map(str::to_string))
        .collect();
    ids.sort();
    ids.dedup();
    ids
}

#[test]
fn plan_into_this_week_also_plans_the_homework_that_was_not_overdue() {
    let scene = scene("j36-rest");
    // Only the Monday essay is overdue; the other two have no session at all yet.
    let items = unfinished(&scene, &[]);
    assert_eq!(items.len(), 1);
    assert_eq!(items[0]["id"], "late");

    let blocks = plan_into_this_week(&scene, &[], true);
    assert_eq!(placed_ids(&blocks), vec!["late", "tue", "wed"]);
}

#[test]
fn without_the_rest_only_the_left_over_homework_is_placed() {
    // The same scene with the rest of the week left out is what shipped, and shows the check above can fail.
    let scene = scene("j36-only");
    let blocks = plan_into_this_week(&scene, &[], false);
    assert_eq!(placed_ids(&blocks), vec!["late"]);
}

#[test]
fn a_session_pinned_in_the_past_stays_and_the_rest_of_the_week_is_still_planned() {
    // Monday 09:00 to 10:00, pinned by hand and not done: it stays where the student put it, its hour gets
    // a new session, and the Tuesday and Wednesday homework are planned as well.
    let scene = scene("j36-pinned");
    let pinned_past = json!({
        "id": "pin", "title": "Monday essay", "kind": "flexible", "assignment_id": "late",
        "days": [0], "start": "09:00", "duration_min": 30, "pinned": true, "completed": false,
        "priority": 3, "energy": "medium",
    });
    let blocks = plan_into_this_week(&scene, std::slice::from_ref(&pinned_past), true);
    let essay: Vec<&Value> = blocks
        .iter()
        .filter(|block| block["assignment_id"] == "late")
        .collect();
    assert_eq!(
        essay.len(),
        2,
        "the pinned session and one new one: {essay:?}"
    );
    let kept = blocks.iter().find(|block| block["id"] == "pin").unwrap();
    assert_eq!(
        (kept["start"].as_str(), kept["pinned"].as_bool()),
        (Some("09:00"), Some(true))
    );
    assert_eq!(placed_ids(&blocks), vec!["late", "tue", "wed"]);
}
