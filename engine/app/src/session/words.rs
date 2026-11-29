//! What a student reads when a request fails: every known service refusal is mapped here to plain
//! static words so no raw service `detail` ever reaches the screen, and shapes that can only come
//! from an app bug fall back to the Report-a-problem sentence while the raw reason is logged.

use flexweek_engine::repeats;
use flexweek_service::{accounts, homework_saves, records, transfer};
use flexweek_store::writes;
use serde_json::Value;

pub const PASSWORD_LENGTH_HINT: &str = "At least 12 characters.";
pub const PASSWORD_REQUIRED: &str = "Type your password (at least 12 characters).";
pub const USERNAME_ERROR: &str = "Use 3 to 32 letters, numbers or underscores, with no spaces.";
pub const WRONG_PASSWORD: &str = "Wrong password. Try again.";
pub const TOO_MANY_TRIES: &str = "Too many tries. Wait 5 minutes, then try again.";
pub const SIGN_IN_WRONG: &str = "Wrong username or password. Try again, or choose Forgot password.";
pub const USERNAME_TAKEN: &str = "That username is taken. Try another.";
pub const WRONG_RECOVERY_CODE: &str =
    "Wrong username or recovery code. Each code works once; try another one.";
/// Said when a session ends, or when sign-in gets a 401 it cannot read.
pub const SIGN_IN_AGAIN: &str =
    "Sign in again. If you were signing in, check your username and password.";
pub const SESSION_ENDED: &str = "Your session ended. Sign in again.";
pub const UNREADABLE: &str =
    "FlexWeek couldn't read its own answer. Close and reopen it, then try again.";

pub const PASSWORD_SAME: &str = "Your new password has to be different from your current one.";
pub const ROUTINE_LIMIT: &str = "You can have up to 50 routines. Delete one to add another.";
pub const HOMEWORK_DONE_SPREAD: &str =
    "This homework is already done, so there's nothing to spread out.";
pub const HOURS_CHECK: &str = "Check the days and times of your study hours and protected time.";
pub const BACKUP_DAMAGED: &str =
    "This backup file is damaged and can't be imported. Nothing was changed.";
pub const HOMEWORK_DELETED: &str =
    "This homework was deleted on another device. FlexWeek reloaded your week; try again.";
pub const HOMEWORK_DELETED_EDITED: &str = "This homework was deleted on another device. Save your changes, then FlexWeek will reload your week.";
pub const RECOVERY_CODE_LENGTH: &str =
    "That recovery code isn't the right length. Check it and try again.";
pub const HOMEWORK_LIMIT: &str =
    "You can have up to 1,000 homework items. Delete one to add another.";
pub const REPEATS_LIMIT: &str = "FlexWeek keeps at most 200 weekly blocks (School, activities and weekly fixed times) in one account. Delete one before adding another.";
pub const REPEAT_NO_DAYS: &str =
    "That change leaves no days, so nothing changed. To remove it, choose Delete instead.";
pub const REPEAT_UNTIL_EARLY: &str = "Until can't be before the day this change starts.";
pub const WEEK_CONFLICT: &str = "This week changed on another device. Reload before saving.";
pub const HOMEWORK_CONFLICT: &str =
    "This homework changed on another device. Reload before saving.";
pub const ROUTINE_CONFLICT: &str = "This routine changed on another device. Reload before saving.";
pub const RESTORE_STALE: &str =
    "This preview is out of date. Preview the saved copy again before restoring.";
pub const IMPORT_STALE: &str =
    "This preview is out of date. Preview the file again before importing.";
pub const TRANSFER_TOO_LARGE: &str = "This account is larger than the 256 KiB transfer limit.";
pub const APP_BUG: &str = "FlexWeek hit a problem and didn't save that. Try again, and if it keeps happening, use Report a problem in Settings > Computer.";

/// The service's details that are a wrong answer at sign-in, not a session that ended.
pub const NOT_AN_EXPIRY: [&str; 3] = [
    accounts::PASSWORD_WRONG,
    accounts::SIGN_IN_WRONG,
    accounts::RECOVER_WRONG,
];

/// The words for a failed request with `status` (0 when no answer came) and the service's `detail`.
pub fn error_words(status: u16, detail: Option<&Value>) -> &'static str {
    error_words_for(status, detail, None).0
}

/// The static student-facing words for a failed request and whether the failure can only come from
/// an app bug (in which case the caller should log the raw detail instead of showing it).
pub fn error_words_for(
    status: u16,
    detail: Option<&Value>,
    path: Option<&str>,
) -> (&'static str, bool) {
    let said = detail.and_then(Value::as_str);
    let route = path.map(|p| p.split('?').next().unwrap_or(p));
    match (status, said) {
        (401, Some(accounts::PASSWORD_WRONG)) => return (WRONG_PASSWORD, false),
        (401, Some(accounts::SIGN_IN_WRONG)) => return (SIGN_IN_WRONG, false),
        (401, Some(accounts::RECOVER_WRONG)) => return (WRONG_RECOVERY_CODE, false),
        (401, Some(accounts::SESSION_ENDED)) => return (SESSION_ENDED, false),
        (409, Some(accounts::USERNAME_TAKEN)) => return (USERNAME_TAKEN, false),
        (409, Some(writes::WEEK_CONFLICT)) => return (WEEK_CONFLICT, false),
        (409, Some(writes::ASSIGNMENT_CONFLICT)) => return (HOMEWORK_CONFLICT, false),
        (409, Some(records::ROUTINE_CONFLICT)) => return (ROUTINE_CONFLICT, false),
        (409, Some(records::RESTORE_STALE)) => return (RESTORE_STALE, false),
        (409, Some(transfer::IMPORT_STALE)) => return (IMPORT_STALE, false),
        (409, Some(records::OPERATION_CONFLICT)) => return (APP_BUG, true),
        (413, Some(transfer::TRANSFER_TOO_LARGE)) => return (TRANSFER_TOO_LARGE, false),
        (422, Some(accounts::PASSWORD_SAME)) => return (PASSWORD_SAME, false),
        (422, Some(records::ROUTINE_LIMIT)) => return (ROUTINE_LIMIT, false),
        (422, Some(homework_saves::SPREAD_DONE)) => return (HOMEWORK_DONE_SPREAD, false),
        (422, Some(writes::ASSIGNMENT_LIMIT)) => return (HOMEWORK_LIMIT, false),
        (422, Some(repeats::REPEATS_FULL)) => return (REPEATS_LIMIT, false),
        (422, Some(repeats::NOTHING_LEFT)) => return (REPEAT_NO_DAYS, false),
        (422, Some(repeats::UNTIL_TOO_EARLY)) => return (REPEAT_UNTIL_EARLY, false),
        (422, Some(writes::ASSIGNMENT_UNKNOWN)) => return (HOMEWORK_DELETED, false),
        _ => {}
    }
    if status == 422 {
        match route {
            Some("/api/account-import" | "/api/account-import/preview") => {
                return (BACKUP_DAMAGED, false);
            }
            Some("/api/auth/recover") if said == Some(accounts::INVALID_INPUT) => {
                return (RECOVERY_CODE_LENGTH, false);
            }
            Some("/api/auth/login" | "/api/auth/register")
                if said == Some(accounts::INVALID_INPUT) =>
            {
                return (USERNAME_ERROR, false);
            }
            Some("/api/preferences") if said == Some(accounts::INVALID_INPUT) => {
                return (HOURS_CHECK, false);
            }
            Some(
                "/api/auth/password"
                | "/api/auth/recovery-codes"
                | "/api/account-export"
                | "/api/auth/account",
            ) if said == Some(accounts::INVALID_INPUT) => {
                return (PASSWORD_REQUIRED, false);
            }
            _ => {}
        }
        if names_a_field(detail, &["password", "new_password", "current_password"]) {
            return (PASSWORD_LENGTH_HINT, false);
        }
        if names_a_field(detail, &["username"]) {
            return (USERNAME_ERROR, false);
        }
        if names_a_field(
            detail,
            &[
                "work_windows",
                "protected_windows",
                "study_windows",
                "availability",
            ],
        ) {
            return (HOURS_CHECK, false);
        }
        return (APP_BUG, true);
    }
    match status {
        0 => (
            "FlexWeek didn't answer. Your changes may not have been saved. Try again.",
            false,
        ),
        400 => (APP_BUG, true),
        401 => (SIGN_IN_AGAIN, false),
        403 => (
            "FlexWeek refused that change. Close and reopen FlexWeek, then try again.",
            false,
        ),
        404 => (
            "This item is no longer available. Reload and try again.",
            false,
        ),
        409 => (
            "The saved data changed or that name is already in use. Reload and try again.",
            false,
        ),
        413 => (
            "This request is too large. Reduce its size and try again.",
            false,
        ),
        429 => (TOO_MANY_TRIES, false),
        503 => (
            "FlexWeek can't open its saved data right now. Keep your changes and try again in a minute.",
            false,
        ),
        _ => ("FlexWeek couldn't finish that action. Try again.", false),
    }
}

/// Writes an unexpected refusal reason to stderr so bug reports can trace it without showing raw
/// service text on screen.
pub fn log_app_bug(status: u16, path: Option<&str>, detail: Option<&Value>) {
    let route = path
        .map(|p| p.split('?').next().unwrap_or(p))
        .unwrap_or("<unknown>");
    match detail {
        Some(value) => eprintln!("FlexWeek refused request {status} on {route}: {value}"),
        None => eprintln!("FlexWeek refused request {status} on {route} (no detail)"),
    }
}

/// Whether a list of validation problems names one of `names` in its `loc` (any case).
fn names_a_field(detail: Option<&Value>, names: &[&str]) -> bool {
    let Some(Value::Array(items)) = detail else {
        return false;
    };
    items.iter().any(|item| {
        item.get("loc")
            .and_then(Value::as_array)
            .is_some_and(|loc| {
                loc.iter().any(|part| {
                    let part = match part {
                        Value::String(text) => text.to_lowercase(),
                        other => other.to_string().to_lowercase(),
                    };
                    names.contains(&part.as_str())
                })
            })
    })
}
