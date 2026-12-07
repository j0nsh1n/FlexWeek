use std::sync::LazyLock;

use flexweek_app::session::next_week_gate::{
    NextWeekAsk, NextWeekGate, NextWeekGateInput, NextWeekOfferInput, next_week_for, next_week_gate,
};
use serde_json::{Map, Value, json};

const WEEK: &str = "2026-09-21";
const NEXT: &str = "2026-09-28";
static SEVEN: LazyLock<Value> = LazyLock::new(|| json!(7));
static EIGHT: LazyLock<Value> = LazyLock::new(|| json!(8));

fn block(id: &str, assignment_id: Option<&str>) -> Value {
    let mut value = json!({
        "id": id,
        "title": "History essay",
        "kind": "flexible",
        "duration_min": 30,
        "days": [0, 1, 2, 3, 4, 5, 6],
    });
    if let Some(assignment_id) = assignment_id {
        value["assignment_id"] = json!(assignment_id);
    }
    value
}

fn assignments(pairs: &[(&str, &str)]) -> Map<String, Value> {
    pairs
        .iter()
        .map(|(id, due)| {
            (
                (*id).to_string(),
                json!({"id": id, "title": "History essay", "due": due}),
            )
        })
        .collect()
}

fn gate_input<'a>(
    ask: Option<NextWeekAsk<'a>>,
    blocks: &'a [Value],
    assignments: &'a Map<String, Value>,
    unsaved_weeks: &'a [String],
) -> NextWeekGateInput<'a> {
    NextWeekGateInput {
        ask,
        block_id: "b1",
        asked_week: WEEK,
        week_start: WEEK,
        revision: &SEVEN,
        blocks,
        assignments,
        unsaved_weeks,
        planning: false,
        busy: false,
        dirty: false,
        conflict: false,
        pending_save: false,
    }
}

fn assert_refuse(gate: NextWeekGate, message: &str) {
    match gate {
        NextWeekGate::Refuse { message: got } => assert_eq!(got, message),
        other => panic!("expected Refuse({message:?}), got {:?}", other.to_json()),
    }
}

#[test]
fn next_week_for_two_ids_returns_none() {
    let blocks = vec![block("b1", Some("a1")), block("b2", Some("a2"))];
    let only = vec!["b1".to_string(), "b2".to_string()];
    let out = next_week_for(NextWeekOfferInput {
        only: Some(&only),
        blocks: &blocks,
        assignments: &assignments(&[("a1", "2026-09-30"), ("a2", "2026-09-30")]),
        week_start: WEEK,
        today_iso: WEEK,
    })
    .unwrap();
    assert!(out.is_none());
}

#[test]
fn next_week_for_unknown_id_returns_none() {
    let blocks = vec![block("b1", Some("a1"))];
    let only = vec!["missing".to_string()];
    let out = next_week_for(NextWeekOfferInput {
        only: Some(&only),
        blocks: &blocks,
        assignments: &assignments(&[("a1", "2026-09-30")]),
        week_start: WEEK,
        today_iso: WEEK,
    })
    .unwrap();
    assert!(out.is_none());
}

#[test]
fn next_week_for_no_assignment_offers_next_week() {
    let blocks = vec![block("b1", None)];
    let only = vec!["b1".to_string()];
    let out = next_week_for(NextWeekOfferInput {
        only: Some(&only),
        blocks: &blocks,
        assignments: &Map::new(),
        week_start: WEEK,
        today_iso: WEEK,
    })
    .unwrap()
    .unwrap();
    assert_eq!(out.block_id, "b1");
    assert_eq!(out.next_start, NEXT);
}

#[test]
fn next_week_for_due_this_week_returns_none() {
    let blocks = vec![block("b1", Some("a1"))];
    let only = vec!["b1".to_string()];
    let out = next_week_for(NextWeekOfferInput {
        only: Some(&only),
        blocks: &blocks,
        assignments: &assignments(&[("a1", "2026-09-25")]),
        week_start: WEEK,
        today_iso: WEEK,
    })
    .unwrap();
    assert!(out.is_none());
}

#[test]
fn next_week_for_due_next_week_returns_offer() {
    let blocks = vec![block("b1", Some("a1"))];
    let only = vec!["b1".to_string()];
    let out = next_week_for(NextWeekOfferInput {
        only: Some(&only),
        blocks: &blocks,
        assignments: &assignments(&[("a1", "2026-09-30")]),
        week_start: WEEK,
        today_iso: WEEK,
    })
    .unwrap()
    .unwrap();
    assert_eq!(out.block_id, "b1");
    assert_eq!(out.next_start, NEXT);
    assert_eq!(
        out.to_json(),
        json!({"block_id": "b1", "next_start": "2026-09-28"})
    );
}

#[test]
fn gate_ignores_when_no_ask() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let gate = next_week_gate(gate_input(None, &blocks, &assignments, &unsaved)).unwrap();
    assert!(matches!(gate, NextWeekGate::Ignore));
    assert_eq!(gate.to_json(), json!({"message": null, "go": null}));
}

#[test]
fn gate_ignores_when_block_id_differs() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "other",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let gate = next_week_gate(gate_input(Some(ask), &blocks, &assignments, &unsaved)).unwrap();
    assert!(matches!(gate, NextWeekGate::Ignore));
}

#[test]
fn gate_ignores_when_asked_week_differs() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: "2026-09-14",
        revision: &SEVEN,
        next_start: NEXT,
    };
    let gate = next_week_gate(gate_input(Some(ask), &blocks, &assignments, &unsaved)).unwrap();
    assert!(matches!(gate, NextWeekGate::Ignore));
}

#[test]
fn gate_refuses_planning() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let mut input = gate_input(Some(ask), &blocks, &assignments, &unsaved);
    input.planning = true;
    let gate = next_week_gate(input).unwrap();
    assert_refuse(gate, "Already planning\u{2026}");
}

#[test]
fn gate_refuses_stale_block_missing() {
    let blocks: Vec<Value> = vec![];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let gate = next_week_gate(gate_input(Some(ask), &blocks, &assignments, &unsaved)).unwrap();
    assert_refuse(
        gate,
        "This week changed in another window. Choose More > Reload this week, then try again.",
    );
}

#[test]
fn gate_refuses_stale_week_changed() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let mut input = gate_input(Some(ask), &blocks, &assignments, &unsaved);
    input.week_start = "2026-09-28";
    let gate = next_week_gate(input).unwrap();
    assert_refuse(
        gate,
        "This week changed in another window. Choose More > Reload this week, then try again.",
    );
}

#[test]
fn gate_refuses_stale_revision_changed() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let mut input = gate_input(Some(ask), &blocks, &assignments, &unsaved);
    input.revision = &EIGHT;
    let gate = next_week_gate(input).unwrap();
    assert_refuse(
        gate,
        "This week changed in another window. Choose More > Reload this week, then try again.",
    );
}

#[test]
fn gate_refuses_conflict() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let mut input = gate_input(Some(ask), &blocks, &assignments, &unsaved);
    input.conflict = true;
    let gate = next_week_gate(input).unwrap();
    assert_refuse(
        gate,
        "This week changed in another window. Choose More > Reload this week, then try again.",
    );
}

#[test]
fn gate_refuses_pending_save() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let mut input = gate_input(Some(ask), &blocks, &assignments, &unsaved);
    input.pending_save = true;
    let gate = next_week_gate(input).unwrap();
    assert_refuse(
        gate,
        "Saving your last change\u{2026} Try Plan again in a moment.",
    );
}

#[test]
fn gate_refuses_parked() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = vec![NEXT.to_string()];
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let gate = next_week_gate(gate_input(Some(ask), &blocks, &assignments, &unsaved)).unwrap();
    assert_refuse(
        gate,
        "Saving your last change\u{2026} Try Plan again in a moment.",
    );
}

#[test]
fn gate_refuses_busy() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let mut input = gate_input(Some(ask), &blocks, &assignments, &unsaved);
    input.busy = true;
    let gate = next_week_gate(input).unwrap();
    assert_refuse(
        gate,
        "Saving your last change\u{2026} Try Plan again in a moment.",
    );
}

#[test]
fn gate_refuses_dirty() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let mut input = gate_input(Some(ask), &blocks, &assignments, &unsaved);
    input.dirty = true;
    let gate = next_week_gate(input).unwrap();
    assert_refuse(
        gate,
        "Saving your last change\u{2026} Try Plan again in a moment.",
    );
}

#[test]
fn gate_planning_beats_stale() {
    let blocks: Vec<Value> = vec![];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let mut input = gate_input(Some(ask), &blocks, &assignments, &unsaved);
    input.planning = true;
    input.revision = &EIGHT;
    let gate = next_week_gate(input).unwrap();
    assert_refuse(gate, "Already planning\u{2026}");
}

#[test]
fn gate_stale_beats_dirty() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let mut input = gate_input(Some(ask), &blocks, &assignments, &unsaved);
    input.dirty = true;
    input.revision = &EIGHT;
    let gate = next_week_gate(input).unwrap();
    assert_refuse(
        gate,
        "This week changed in another window. Choose More > Reload this week, then try again.",
    );
}

#[test]
fn gate_go_returns_next_start_and_due() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let ask = NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &SEVEN,
        next_start: NEXT,
    };
    let gate = next_week_gate(gate_input(Some(ask), &blocks, &assignments, &unsaved)).unwrap();
    match gate {
        NextWeekGate::Go { next_start, due } => {
            assert_eq!(next_start, NEXT);
            assert_eq!(due.as_deref(), Some("2026-09-30"));
        }
        other => panic!("expected Go, got {:?}", other.to_json()),
    }
}

/// A week that does not start on Monday spans two stored weeks, so its revision is a pair.
#[test]
fn gate_compares_a_two_week_revision() {
    let blocks = vec![block("b1", Some("a1"))];
    let assignments = assignments(&[("a1", "2026-09-30")]);
    let unsaved = Vec::new();
    let asked = json!([3, 4]);
    let moved_on = json!([3, 5]);
    let ask = || NextWeekAsk {
        block_id: "b1",
        week_start: WEEK,
        revision: &asked,
        next_start: NEXT,
    };
    let mut input = gate_input(Some(ask()), &blocks, &assignments, &unsaved);
    input.revision = &asked;
    assert!(matches!(
        next_week_gate(input).unwrap(),
        NextWeekGate::Go { .. }
    ));
    let mut input = gate_input(Some(ask()), &blocks, &assignments, &unsaved);
    input.revision = &moved_on;
    assert_refuse(
        next_week_gate(input).unwrap(),
        "This week changed in another window. Choose More > Reload this week, then try again.",
    );
}
