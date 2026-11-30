"""What the student reads when the server refuses a request: known reasons get plain words,
and app-bug shapes fall back to the Report-a-problem line without leaking raw details."""

from __future__ import annotations

import pytest

pytest.importorskip("PySide6")

from desktop.native.client import PASSWORD_LENGTH_HINT, USERNAME_ERROR, _error

APP_BUG = (
    "FlexWeek hit a problem and didn't save that. Try again, and if it keeps happening, "
    "use Report a problem in Settings > Computer."
)


def test_a_bad_username_is_named() -> None:
    err = _error(
        422,
        [
            {
                "type": "string_too_short",
                "loc": ["body", "username"],
                "msg": "String should have at least 3 characters",
                "input": "x",
            }
        ],
    )
    assert err.message == USERNAME_ERROR
    generic = _error(422, [{"type": "value_error", "loc": ["body", "title"], "msg": "title required"}])
    assert generic.message == APP_BUG


def test_a_short_password_names_the_field_instead_of_a_generic_check() -> None:
    err = _error(
        422,
        [
            {
                "type": "string_too_short",
                "loc": ["body", "password"],
                "msg": "String should have at least 12 characters",
                "input": "x",
            }
        ],
    )
    assert err.message == PASSWORD_LENGTH_HINT
    generic = _error(422, [{"type": "value_error", "loc": ["body", "title"], "msg": "title required"}])
    assert generic.message == APP_BUG
    assert "x" not in err.message


@pytest.mark.parametrize(
    ("status", "detail", "expected"),
    [
        (
            422,
            "New password must be different",
            "Your new password has to be different from your current one.",
        ),
        (
            422,
            "An account holds at most 50 routines",
            "You can have up to 50 routines. Delete one to add another.",
        ),
        (
            422,
            "completed assignments cannot be spread",
            "This homework is already done, so there's nothing to spread out.",
        ),
        (
            422,
            [{"type": "value_error", "loc": ["body", "work_windows"], "msg": "bad"}],
            "Check the days and times of your study hours and protected time.",
        ),
        (409, "This operation was already used with different data.", APP_BUG),
        (422, "week_start must be a Monday from 2000-01-03 through 2099-12-28, or 1999-12-27", APP_BUG),
    ],
)
def test_mapped_refusals_and_bug_fallback(status: int, detail: object, expected: str) -> None:
    assert _error(status, detail).message == expected


def test_no_raw_service_detail_reaches_the_words() -> None:
    sentinel = "RAW_INTERNAL_DETAIL_SENTINEL_7f3a"
    for status in (0, 400, 401, 403, 404, 409, 413, 422, 429, 500, 503):
        assert sentinel not in _error(status, sentinel).message
        assert sentinel not in _error(status, [{"loc": ["body", "x"], "msg": sentinel}]).message
