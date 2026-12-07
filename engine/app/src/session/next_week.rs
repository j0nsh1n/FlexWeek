//! Place now's next-week request and commit: what is sent to solve next week, and the one Undo
//! step that moves the block once the solver answers. The window sends requests and applies it.

use serde_json::{Map, Value, json};

use super::next_week_gate::find_block;
use super::plan::{self, PlanAnswerInput, PlanClock, PlanInput, PlanPreparation};

pub struct NextWeekRequestInput<'a> {
    pub this_week: &'a [Value],
    pub fetched: &'a Value,
    pub block_id: &'a str,
    pub asked_week: &'a str,
    pub due: Option<&'a str>,
    pub next_start: &'a str,
    pub fresh_id: &'a str,
    pub assignments: &'a Map<String, Value>,
    pub assignments_basis: &'a [Value],
    pub preferences: Option<&'a Value>,
    pub clock: PlanClock<'a>,
}

#[derive(Debug, Clone, PartialEq)]
pub enum NextWeekRequest {
    Stop {
        message: String,
    },
    Ready {
        body: Value,
        progress: String,
        carry: Value,
    },
}

impl NextWeekRequest {
    pub fn to_json(&self) -> Value {
        match self {
            Self::Stop { message } => json!({
                "message": message,
                "body": Value::Null,
                "progress": Value::Null,
                "carry": Value::Null,
            }),
            Self::Ready {
                body,
                progress,
                carry,
            } => json!({
                "message": Value::Null,
                "body": body,
                "progress": progress,
                "carry": carry,
            }),
        }
    }
}

pub struct NextWeekCommitInput<'a> {
    pub carry: &'a Value,
    pub trace: &'a Value,
    pub week_start: &'a str,
    pub blocks: &'a [Value],
    pub assignments: &'a Map<String, Value>,
    pub assignments_basis: &'a [Value],
    pub preferences: Option<&'a Value>,
    pub clock: PlanClock<'a>,
}

#[derive(Debug, Clone, PartialEq)]
pub struct NextWeekCommit {
    pub words: String,
    pub apply: Option<Value>,
}

impl NextWeekCommit {
    pub fn to_json(&self) -> Value {
        json!({
            "words": self.words,
            "apply": self.apply,
        })
    }
}

pub fn next_week_request(input: NextWeekRequestInput<'_>) -> Result<NextWeekRequest, String> {
    let next_blocks = match input.fetched.get("blocks") {
        None | Some(Value::Null) => Vec::new(),
        Some(Value::Array(items)) => items.clone(),
        Some(_) => return Err("fetched blocks must be a list".to_string()),
    };
    let revision = match input.fetched.get("revision") {
        None | Some(Value::Null) => json!(0),
        Some(value) => value.clone(),
    };

    if find_block(input.this_week, input.block_id).is_none() {
        return Ok(NextWeekRequest::Stop {
            message: plan::WEEK_CONFLICT.to_string(),
        });
    }

    let moved = match plan::move_to_next_week(
        input.this_week,
        &next_blocks,
        input.block_id,
        input.due,
        input.next_start,
        input.fresh_id,
    ) {
        Ok(moved) => moved,
        Err(message) => return Ok(NextWeekRequest::Stop { message }),
    };

    let named = vec![moved.block_id.clone()];
    let saved_weeks: Vec<String> = Vec::new();
    let prepared_weeks = Map::new();
    let prepared = plan::prepare_plan(PlanInput {
        planning: false,
        conflict: false,
        pending_save: false,
        week_start: input.next_start,
        blocks: &moved.next_week,
        assignments: input.assignments,
        assignments_basis: input.assignments_basis,
        preferences: input.preferences,
        saved_weeks: &saved_weeks,
        split_whole: &named,
        clock: input.clock,
        everything: false,
        only: Some(&named),
        earliest_first: true,
        prepared_weeks: Some(&prepared_weeks),
        overdue: None,
        with_rest: false,
    })?;

    match prepared {
        PlanPreparation::Ready {
            body,
            targets,
            shares,
            week,
            ..
        } => {
            let carry = json!({
                "block_id": input.block_id,
                "moved_id": moved.block_id,
                "asked_week": input.asked_week,
                "next_start": input.next_start,
                "this_week": moved.this_week,
                "next_week": moved.next_week,
                "next_before": next_blocks,
                "revision": revision,
                "source_week": week,
                "targets": targets,
                "shares": shares,
            });
            Ok(NextWeekRequest::Ready {
                body,
                progress: plan::PLANNING.to_string(),
                carry,
            })
        }
        PlanPreparation::Blocked { message, .. } | PlanPreparation::WeekOver { message } => {
            Ok(NextWeekRequest::Stop { message })
        }
        PlanPreparation::FetchEarlier { .. } | PlanPreparation::Empty => {
            Ok(NextWeekRequest::Stop {
                message: String::new(),
            })
        }
    }
}

pub fn next_week_commit(
    input: NextWeekCommitInput<'_>,
    fresh_id: impl FnMut() -> String,
) -> Result<NextWeekCommit, String> {
    let block_id = text_field(input.carry, "block_id")?;
    let asked_week = text_field(input.carry, "asked_week")?;
    if input.week_start != asked_week || find_block(input.blocks, block_id).is_none() {
        return Ok(NextWeekCommit {
            words: plan::WEEK_CONFLICT.to_string(),
            apply: None,
        });
    }

    let moved_id = text_field(input.carry, "moved_id")?;
    let next_start = text_field(input.carry, "next_start")?;
    let next_week = list_field(input.carry, "next_week")?;
    let source_week = list_field(input.carry, "source_week")?;
    let next_before = list_field(input.carry, "next_before")?;
    let this_week = list_field(input.carry, "this_week")?;
    let revision = input
        .carry
        .get("revision")
        .ok_or("carry revision is missing")?;
    let targets = string_list_field(input.carry, "targets")?;
    let shares = list_field(input.carry, "shares")?;

    let needs_time = Map::new();
    let answer = plan::apply_plan_answer(
        PlanAnswerInput {
            original_blocks: next_week,
            source_week,
            trace: input.trace,
            targets: &targets,
            assignments: input.assignments,
            assignments_basis: input.assignments_basis,
            week_start: next_start,
            preferences: input.preferences,
            shares,
            needs_time: &needs_time,
            clock: input.clock,
            earliest_first: true,
            overdue: None,
            new_left: None,
        },
        fresh_id,
    )?;

    // A focus split replaces the moved block, so its placed row still says where the solve put it.
    let block_after = find_block(&answer.blocks, moved_id)
        .or_else(|| {
            let placed = answer.trace.get("placed")?.as_array()?;
            find_block(placed, moved_id)
        })
        .cloned()
        .unwrap_or_else(|| Value::Object(Map::new()));
    let mut words = plan::next_week_sentence(&block_after, next_start)?;

    if answer.no_room {
        return Ok(NextWeekCommit { words, apply: None });
    }

    let stays = find_block(this_week, block_id).is_some();
    let blocks: Vec<Value> = if stays {
        input.blocks.to_vec()
    } else {
        input
            .blocks
            .iter()
            .filter(|block| block.get("id").and_then(Value::as_str) != Some(block_id))
            .cloned()
            .collect()
    };
    let prior_update = json!({
        "week_start": next_start,
        "before": next_before,
        "after": answer.blocks,
        "revision": revision,
    });
    words.push_str(&answer.split_note);
    let apply = json!({
        "blocks": blocks,
        "prior_updates": [prior_update],
        "history_label": "planning the week",
        "dirty": true,
    });
    Ok(NextWeekCommit {
        words,
        apply: Some(apply),
    })
}

fn text_field<'a>(carry: &'a Value, key: &str) -> Result<&'a str, String> {
    carry
        .get(key)
        .and_then(Value::as_str)
        .ok_or_else(|| format!("carry {key} must be a string"))
}

fn list_field<'a>(carry: &'a Value, key: &str) -> Result<&'a [Value], String> {
    carry
        .get(key)
        .and_then(Value::as_array)
        .map(Vec::as_slice)
        .ok_or_else(|| format!("carry {key} must be a list"))
}

fn string_list_field(carry: &Value, key: &str) -> Result<Vec<String>, String> {
    let items = list_field(carry, key)?;
    items
        .iter()
        .map(|item| {
            item.as_str()
                .map(str::to_string)
                .ok_or_else(|| format!("carry {key} must hold strings"))
        })
        .collect()
}
