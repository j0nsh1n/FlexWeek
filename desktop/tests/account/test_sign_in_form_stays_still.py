"""The sign-in form does not move when a message appears (J42).

Expected behaviour:
1. "Signed out." or an error appearing above Sign in leaves Keep me signed in and Sign in where they were,
   so a click aimed at the switch cannot land on the button.
2. An error is shown in the theme's error colour and announced as an alert; "Signed out." is a notice.
3. Sign in, Create account and Reset password each start with Keep me signed in ticked, whatever was
   chosen on the form before.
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
from desktop.tests.window_support import qapp  # noqa: F401

SIGNED_OUT = "Signed out."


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


@pytest.mark.parametrize("form", ["showSignIn", "showCreate", "showReset"])
def test_every_form_starts_with_keep_me_signed_in_ticked(
    qapp: QApplication, material_launches: LightLaunches, form: str
) -> None:
    window = material_launches.launch()
    bridge = account(window)
    bridge.setKeepSignedIn(False)
    pump(qapp)
    assert qml(window, "keepSignedIn").property("checked") is False

    getattr(bridge, form)()
    pump(qapp)

    assert bridge.keepSignedIn is True
    assert qml(window, "keepSignedIn").property("checked") is True
