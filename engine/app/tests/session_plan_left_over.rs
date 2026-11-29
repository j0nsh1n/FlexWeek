//! J36: "Plan into this week" places the overdue and left-over homework and then plans the rest of the
//! week as an ordinary Plan does. These run the real pieces end to end: the unfinished list, the
//! preparation, the planner behind `/api/solve` and the answer, against a scratch database.

use flexweek_app::session::plan::{
    PlanAnswerInput, PlanClock, PlanInput, PlanPreparation, apply_plan_answer, prepare_plan,
};
use flexweek_app::session::plan_flow::{PlanFlow, SolveCommitInput};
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

/// What "Plan into this week" leaves behind, as the window sees it.
struct Outcome {
    blocks: Vec<Value>,
    /// The plan changed the week, so it is saved and Undo is offered.
    changed: bool,
    undo_offered: bool,
    /// Writes to earlier saved weeks.
    prior_updates: Vec<Value>,
    /// Words said before the rest of the week was planned.
    said: Option<String>,
}

/// Where the earlier saved weeks stand when the plan runs.
#[derive(Default)]
struct Earlier {
    weeks: Map<String, Value>,
}

/// "Plan into this week" as the window runs it: prepare the left-over sessions, then solve. `rest` says
/// whether the rest of the week is planned too. `ids` names the work; `None` is what Before planning lists.
fn run(
    scene: &Scene,
    held: &[Value],
    rest: bool,
    ids: Option<Vec<String>>,
    earlier: &Earlier,
) -> Outcome {
    let ids: Vec<String> = ids.unwrap_or_else(|| {
        unfinished(scene, held)
            .iter()
            .map(|item| item["id"].as_str().unwrap().to_string())
            .collect()
    });
    let mut fresh = (1..).map(|n| format!("fresh-{n}"));
    let (blocks, made, overdue_targets, only, said) = match plan_unfinished(
        UnfinishedPlanInput {
            week_start: WEEK,
            blocks: held,
            assignments: &scene.assignments,
            assignments_basis: held,
            assignment_ids: &ids,
            now: ClockNow::at(TODAY, 15, 0),
            with_rest: rest,
        },
        &mut fresh,
    )
    .unwrap()
    {
        UnfinishedPlan::Ready {
            blocks,
            made,
            ordinary_targets,
            overdue_targets,
        } => {
            let only: Vec<String> = ordinary_targets
                .iter()
                .chain(&overdue_targets)
                .cloned()
                .collect();
            (blocks, made, overdue_targets, only, None)
        }
        UnfinishedPlan::RestOnly { say, blocks } => {
            (blocks, Vec::new(), Vec::new(), Vec::new(), Some(say))
        }
        UnfinishedPlan::Say(words) => panic!("stopped before planning the rest: {words}"),
    };
    let split_whole: Vec<String> = Vec::new();
    let saved_weeks: Vec<String> = earlier.weeks.keys().cloned().collect();
    let PlanPreparation::Ready {
        body,
        targets,
        shares,
        week,
        prior_updates,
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
        prepared_weeks: Some(&earlier.weeks),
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
    let answer = apply_plan_answer(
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
    .unwrap();
    let commit = PlanFlow::default()
        .solve_apply_commit(&SolveCommitInput {
            needs_time: Value::Object(answer.needs_time.clone()),
            split_note: json!(answer.split_note),
            changed: answer.changed,
            placed_note: answer.placed_note.clone(),
            placed_where: json!(answer.placed_where),
            dirty: true,
            dirty_assignments: &[],
            prior_updates: json!(prior_updates),
            targets: &targets,
            join: false,
            only_is_some: true,
            step_id: "step-1".into(),
        })
        .unwrap();
    Outcome {
        blocks: answer.blocks,
        changed: answer.changed,
        undo_offered: commit.plan,
        prior_updates,
        said,
    }
}

fn plan_into_this_week(scene: &Scene, held: &[Value], rest: bool) -> Vec<Value> {
    run(scene, held, rest, None, &Earlier::default()).blocks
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

fn duration_of(blocks: &[Value], assignment: &str) -> i64 {
    blocks
        .iter()
        .filter(|block| block["assignment_id"] == assignment)
        .map(|block| block["duration_min"].as_i64().unwrap_or(0))
        .sum()
}

fn hand_block(
    id: &str,
    assignment: &str,
    day: i64,
    start: &str,
    minutes: i64,
    pinned: bool,
) -> Value {
    json!({
        "id": id, "title": assignment, "kind": "flexible", "assignment_id": assignment,
        "days": [day], "start": start, "duration_min": minutes, "pinned": pinned, "completed": false,
        "priority": 3, "energy": "medium",
    })
}

#[test]
fn an_hour_left_in_an_earlier_week_is_planned_once_not_twice() {
    // The Lab report is due Wednesday and its only hour is still waiting in the week before. Plan into this
    // week gives it one new session for that hour; the waiting one stays where it was.
    let mut scene = scene("j36r2-double");
    let mut lab = homework("lab", "Lab report", "2026-09-23T23:59", 60);
    save_homework(&scene.db.path, scene.user, "lab", &lab).unwrap();
    lab = as_held(lab);
    lab["session_weeks"] = json!(["2026-09-14"]);
    scene.assignments.insert("lab".into(), lab);
    let mut earlier = Earlier::default();
    earlier.weeks.insert(
        "2026-09-14".into(),
        json!({
            "blocks": [{
                "id": "old", "title": "Lab report", "kind": "flexible", "assignment_id": "lab",
                "days": [4], "duration_min": 60, "completed": false, "priority": 3, "energy": "medium",
            }],
            "revision": 0,
        }),
    );
    let outcome = run(&scene, &[], true, Some(vec!["lab".into()]), &earlier);
    assert_eq!(
        duration_of(&outcome.blocks, "lab"),
        60,
        "one hour of work, not two: {:?}",
        outcome.blocks
    );
    assert!(
        outcome.prior_updates.is_empty(),
        "the hour in the earlier week stays where it was: {:?}",
        outcome.prior_updates
    );
}

#[test]
fn a_small_overdue_item_does_not_stop_the_rest_of_the_week_from_being_planned() {
    // The essay has 5 minutes left, too little to plan. The Tuesday and Wednesday homework still are.
    let mut scene = scene("j36r2-small");
    scene.assignments.get_mut("late").unwrap()["focus_minutes"] = json!(25);
    let outcome = run(&scene, &[], true, None, &Earlier::default());
    assert_eq!(placed_ids(&outcome.blocks), vec!["tue", "wed"]);
    assert!(
        outcome
            .said
            .as_deref()
            .is_some_and(|words| words.contains("5 min left")),
        "the small item is still named: {:?}",
        outcome.said
    );
}

#[test]
fn a_session_pinned_in_the_future_is_not_moved_and_only_the_uncovered_minutes_are_planned() {
    // 90 minutes of essay: an hour pinned by hand on Wednesday 15:00, 30 minutes with no slot.
    let mut scene = scene("j36r2-pinned-future");
    scene.assignments.get_mut("late").unwrap()["estimate_min"] = json!(90);
    scene.assignments.get_mut("late").unwrap()["unplanned_min"] = json!(30);
    scene.assignments.get_mut("late").unwrap()["planned_min"] = json!(60);
    let pinned = hand_block("pin-future", "late", 2, "15:00", 60, true);
    for rest in [false, true] {
        let blocks = plan_into_this_week(&scene, std::slice::from_ref(&pinned), rest);
        let kept = blocks
            .iter()
            .find(|block| block["id"] == "pin-future")
            .unwrap();
        assert_eq!(
            (
                kept["days"].clone(),
                kept["start"].as_str(),
                kept["pinned"].as_bool()
            ),
            (json!([2]), Some("15:00"), Some(true)),
            "rest={rest}: {kept:?}"
        );
        assert_eq!(duration_of(&blocks, "late"), 90, "rest={rest}: {blocks:?}");
    }
}

#[test]
fn a_session_already_under_way_is_not_moved() {
    // 14:30 to 15:30 on Monday, the clock at 15:00: begun, so it stays even though it is not pinned.
    let mut scene = scene("j36r2-begun");
    scene.assignments.get_mut("late").unwrap()["estimate_min"] = json!(90);
    scene.assignments.get_mut("late").unwrap()["unplanned_min"] = json!(30);
    scene.assignments.get_mut("late").unwrap()["planned_min"] = json!(60);
    let begun = hand_block("begun", "late", 0, "14:30", 60, false);
    let blocks = plan_into_this_week(&scene, std::slice::from_ref(&begun), true);
    let kept = blocks.iter().find(|block| block["id"] == "begun").unwrap();
    assert_eq!(kept["start"].as_str(), Some("14:30"), "{kept:?}");
}

#[test]
fn plan_into_this_week_that_placed_something_offers_undo() {
    let scene = scene("j36r2-undo");
    let outcome = run(&scene, &[], true, None, &Earlier::default());
    assert!(outcome.changed, "the week changed");
    assert!(
        outcome.undo_offered,
        "Undo is offered after a plan that placed something"
    );
}
