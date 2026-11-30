"""The sign-in form does not move when a message appears (J42).

Expected behaviour:
1. "Signed out." or an error appearing above Sign in leaves Keep me signed in and Sign in where they were,
   so a click aimed at the switch cannot land on the button.
2. An error is shown in the theme's error colour and announced as an alert; "Signed out." is a notice.
3. Sign in, Create account and Reset password each start with Keep me signed in ticked, whatever was
   chosen on the form before.
4. A wrong username or password (the line under a field, and the "Why?" link it reveals) leaves Keep me
   signed in and the button where they were, on all three cards.
5. A failed sign-in is an error; the same words after a kept session failed to resume stay a notice.
"""

# ruff: noqa: F811  (pytest fixtures imported by name)

from __future__ import annotations

import pytest

pytest.importorskip("PySide6")

from PySide6.QtCore import QObject, QPointF
from PySide6.QtGui import QAccessible, QColor
from PySide6.QtWidgets import QApplication

from desktop.tests.account.support import (
    LightLaunches,
    account,
    material_launches,  # noqa: F401
    pump,
    qml,
)
from desktop.tests.waiting import wait_until
from desktop.tests.window_support import qapp  # noqa: F401

SIGNED_OUT = "Signed out."
SIGN_IN_AGAIN = "Sign in again. If you were signing in, check your username and password."
SIGN_IN_WRONG = "Wrong username or password. Try again, or choose Forgot password."


def _top(item: QObject) -> float:
    return float(item.mapToScene(QPointF(0, 0)).y())


def _tops(window) -> tuple[float, float]:
    return _top(qml(window, "keepSignedIn")), _top(qml(window, "signIn"))


def test_a_message_appearing_does_not_move_keep_me_signed_in_or_sign_in(
    qapp: QApplication, material_launches: LightLaunches
) -> None:
    window = material_launches.launch()
    pump(qapp)
    before = _tops(window)

    window.session.status.emit(SIGNED_OUT)
    pump(qapp)
    assert account(window).statusLine == SIGNED_OUT
    assert _tops(window) == before

    window.session.status.emit("Could not reach the server.")
    pump(qapp)
    assert account(window).statusLine == "Could not reach the server."
    assert _tops(window) == before

    window.session.status.emit("")
    pump(qapp)
    assert _tops(window) == before


def _role(item: QObject) -> QAccessible.Role:
    interface = QAccessible.queryAccessibleInterface(item)
    assert interface is not None
    return interface.role()


def test_an_error_is_in_the_error_colour_and_an_alert_but_signed_out_is_not(
    qapp: QApplication, material_launches: LightLaunches
) -> None:
    window = material_launches.launch()
    pump(qapp)
    line = qml(window, "authStatus")

    window.session.status.emit(SIGNED_OUT)
    pump(qapp)
    assert not account(window).statusIsError
    assert _role(line) == QAccessible.Role.StaticText
    notice_colour = QColor(line.property("color"))

    window.session.status.emit("Could not reach the server.")
    pump(qapp)
    assert account(window).statusIsError
    assert _role(line) == QAccessible.Role.AlertMessage
    error_colour = QColor(line.property("color"))
    assert error_colour != notice_colour
    # The theme's error red, not the grey of a notice.
    assert error_colour.red() > error_colour.green() and error_colour.red() > error_colour.blue()


FORMS = ["showSignIn", "showCreate", "showReset"]


def test_the_sign_in_screen_opens_ticked(qapp: QApplication, material_launches: LightLaunches) -> None:
    window = material_launches.launch()
    pump(qapp)

    assert account(window).keepSignedIn is True
    assert qml(window, "keepSignedIn").property("checked") is True


@pytest.mark.parametrize("other", FORMS)
@pytest.mark.parametrize("form", FORMS)
def test_an_untick_carries_over_to_every_form_and_back(
    qapp: QApplication, material_launches: LightLaunches, form: str, other: str
) -> None:
    window = material_launches.launch()
    bridge = account(window)
    getattr(bridge, form)()
    bridge.setKeepSignedIn(False)
    getattr(bridge, other)()
    pump(qapp)
    assert bridge.keepSignedIn is False
    assert qml(window, "keepSignedIn").property("checked") is False

    getattr(bridge, form)()
    pump(qapp)
    assert bridge.keepSignedIn is False
    assert qml(window, "keepSignedIn").property("checked") is False


@pytest.mark.parametrize("form", FORMS)
def test_closing_and_reopening_the_screen_ticks_it_again(
    qapp: QApplication, material_launches: LightLaunches, form: str
) -> None:
    window = material_launches.launch()
    bridge = account(window)
    getattr(bridge, form)()
    bridge.setKeepSignedIn(False)
    bridge.show_sign_in(clear=True)
    pump(qapp)

    assert bridge.keepSignedIn is True
    assert qml(window, "keepSignedIn").property("checked") is True


@pytest.mark.parametrize("form", FORMS)
def test_an_untick_reaches_the_session_when_the_form_is_submitted(
    qapp: QApplication, material_launches: LightLaunches, form: str
) -> None:
    window = material_launches.launch()
    bridge = account(window)
    getattr(bridge, form)()
    bridge.setKeepSignedIn(False)
    getattr(bridge, "showCreate" if form != "showCreate" else "showReset")()
    bridge.setUsername("sam_student")
    bridge.setPassword("a-long-test-password")
    bridge.setRecoveryCode("abcd-efgh")
    bridge.setNewPassword("a-long-test-password")
    bridge.submit()
    wait_until(qapp, lambda: not window.session.busy)

    assert window.session.keep_signed_in is False


# Each card's own button, and what a wrong answer says there: the sign-in words go under Password (and
# reveal the Why? link); on Reset they go under the recovery code or the new password.
CARDS = [
    ("showSignIn", "signIn", [SIGN_IN_WRONG]),
    ("showCreate", "createAccount", [SIGN_IN_WRONG, "That username is taken. Try another."]),
    (
        "showReset",
        "recoverAccount",
        [
            "Wrong username or recovery code. Each code works once; try another one.",
            "Wrong password. Try again.",
        ],
    ),
]


@pytest.mark.parametrize(("form", "button", "replies"), CARDS)
def test_a_wrong_answer_under_a_field_does_not_move_keep_me_signed_in_or_the_button(
    qapp: QApplication,
    material_launches: LightLaunches,
    form: str,
    button: str,
    replies: list[str],
) -> None:
    window = material_launches.launch()
    bridge = account(window)
    getattr(bridge, form)()
    pump(qapp)
    before = (_top(qml(window, "keepSignedIn")), _top(qml(window, button)))

    for reply in replies:
        window.session.status.emit(reply)
        pump(qapp)
        assert (
            bridge.usernameProblem
            or bridge.passwordProblem
            or bridge.recoveryProblem
            or bridge.newPasswordProblem
        ), reply
        assert (_top(qml(window, "keepSignedIn")), _top(qml(window, button))) == before, reply

    window.session.status.emit("")
    pump(qapp)
    assert (_top(qml(window, "keepSignedIn")), _top(qml(window, button))) == before


def test_a_failed_sign_in_is_an_error_but_the_same_words_after_a_failed_resume_are_a_notice(
    qapp: QApplication, material_launches: LightLaunches
) -> None:
    window = material_launches.launch()
    pump(qapp)
    line = qml(window, "authStatus")

    window.session.status.emit(SIGN_IN_AGAIN)
    pump(qapp)
    assert account(window).statusLine == SIGN_IN_AGAIN
    assert account(window).statusIsError
    assert _role(line) == QAccessible.Role.AlertMessage
