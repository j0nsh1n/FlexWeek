//! Whether Place now may offer next week, and whether its Yes may still go ahead.

use serde_json::{Map, Value, json};

use super::plan;

pub struct NextWeekOfferInput<'a> {
    pub only: Option<&'a [String]>,
    pub blocks: &'a [Value],
    pub assignments: &'a Map<String, Value>,
    pub week_start: &'a str,
    pub today_iso: &'a str,
}

pub struct NextWeekOffer {
    pub block_id: String,
    pub next_start: String,
}

impl NextWeekOffer {
    pub fn to_json(&self) -> Value {
        json!({
            "block_id": self.block_id,
            "next_start": self.next_start,
        })
    }
}

pub fn next_week_for(input: NextWeekOfferInput<'_>) -> Result<Option<NextWeekOffer>, String> {
    let Some([block_id]) = input.only else {
        return Ok(None);
    };
    let Some(block) = find_block(input.blocks, block_id) else {
        return Ok(None);
    };
    let due = due_of(block, input.assignments);
    let Some(next_start) = plan::next_week_offer(input.week_start, input.today_iso, due)? else {
        return Ok(None);
    };
    Ok(Some(NextWeekOffer {
        block_id: block_id.clone(),
        next_start,
    }))
}

pub struct NextWeekAsk<'a> {
    pub block_id: &'a str,
    pub week_start: &'a str,
    /// A number, or two when the shown week spans two stored weeks. Only ever compared.
    pub revision: &'a Value,
    pub next_start: &'a str,
}

pub struct NextWeekGateInput<'a> {
    pub ask: Option<NextWeekAsk<'a>>,
    pub block_id: &'a str,
    pub asked_week: &'a str,
    pub week_start: &'a str,
    pub revision: &'a Value,
    pub blocks: &'a [Value],
    pub assignments: &'a Map<String, Value>,
    pub unsaved_weeks: &'a [String],
    pub planning: bool,
    pub busy: bool,
    pub dirty: bool,
    pub conflict: bool,
    pub pending_save: bool,
}

pub enum NextWeekGate {
    Ignore,
    Refuse {
        message: String,
    },
    Go {
        next_start: String,
        due: Option<String>,
    },
}

impl NextWeekGate {
    pub fn to_json(&self) -> Value {
        match self {
            Self::Ignore => json!({"message": Value::Null, "go": Value::Null}),
            Self::Refuse { message } => json!({"message": message, "go": Value::Null}),
            Self::Go { next_start, due } => json!({
                "message": Value::Null,
                "go": {
                    "next_start": next_start,
                    "due": due,
                }
            }),
        }
    }
}

pub fn next_week_gate(input: NextWeekGateInput<'_>) -> Result<NextWeekGate, String> {
    let Some(ask) = input.ask else {
        return Ok(NextWeekGate::Ignore);
    };
    if ask.block_id != input.block_id || ask.week_start != input.asked_week {
        return Ok(NextWeekGate::Ignore);
    }

    let block = find_block(input.blocks, input.block_id);
    let stale =
        block.is_none() || input.week_start != input.asked_week || ask.revision != input.revision;
    let parked = input
        .unsaved_weeks
        .iter()
        .any(|week| week == ask.next_start);
    if input.planning {
        return Ok(NextWeekGate::Refuse {
            message: plan::PLANNING_BUSY.to_string(),
        });
    }
    if input.conflict || stale {
        return Ok(NextWeekGate::Refuse {
            message: plan::WEEK_CONFLICT.to_string(),
        });
    }
    // A request already in flight would lose its own reply to ours, and unsaved edits are not
    // stored yet, so both take the save's waiting words.
    if input.pending_save || parked || input.busy || input.dirty {
        return Ok(NextWeekGate::Refuse {
            message: plan::SAVING_WAIT.to_string(),
        });
    }

    let due = block
        .and_then(|block| due_of(block, input.assignments))
        .map(str::to_string);
    Ok(NextWeekGate::Go {
        next_start: ask.next_start.to_string(),
        due,
    })
}

pub(super) fn find_block<'a>(blocks: &'a [Value], id: &str) -> Option<&'a Value> {
    blocks
        .iter()
        .find(|block| block.get("id").and_then(Value::as_str) == Some(id))
}

/// None for a block with no homework, or homework with no due date.
fn due_of<'a>(block: &Value, assignments: &'a Map<String, Value>) -> Option<&'a str> {
    let id = block.get("assignment_id")?.as_str()?;
    assignments.get(id)?.get("due")?.as_str()
}
