"""Signing in, creating an account or resetting a password clears stale notices and errors (J28).

Expected behaviour:
1. On Reset password, a wrong recovery code followed by the right one signs in and leaves no
   snackbar notice, status line or form error holding the wrong-code words, and announces nothing stale.
2. Signing back in after signing out leaves no stale "Signed out." in the snackbar or status line.
3. Any leftover snackbar notice is cleared on sign-in without announcing anything stale.
"""

# ruff: noqa: F811  (pytest fixtures imported by name)

from __future__ import annotations

import pytest

pytest.importorskip("PySide6")

from PySide6.QtWidgets import QApplication

from desktop.native import fields
from desktop.tests.account.support import (
    OTHER_PASSWORD,
    LightLaunches,
    account,
    create,
    fill,
    material_launches,  # noqa: F401
    pump,
    sign_out,
    skip_setup,
    through_recovery,
)
from desktop.tests.waiting import wait_until
from desktop.tests.window_support import PASSWORD, qapp  # noqa: F401


def _snack_text(window) -> str:
    page = window._material_page
    assert page is not None
    return str(page.bridge.snackText)


def test_wrong_recovery_code_then_right_code_leaves_no_stale_snackbar_or_status(
    qapp: QApplication, material_launches: LightLaunches, monkeypatch: pytest.MonkeyPatch
) -> None:
    window = material_launches.launch()
    bridge = account(window)
    codes = create(qapp, window, "recover_student")
    through_recovery(qapp, window)
    skip_setup(qapp, window)
    sign_out(qapp, window)
    pump(qapp, 5)

    bridge.showReset()
    bridge.setUsername("recover_student")
    bridge.setRecoveryCode("wrong-code-0000")
    bridge.setNewPassword(OTHER_PASSWORD)
    bridge.submit()
    wait_until(qapp, lambda: bridge.recoveryProblem != "" and not window.session.busy)
    assert "Wrong username or recovery code" in bridge.recoveryProblem
    assert _snack_text(window) == ""

    announced: list[str] = []
    monkeypatch.setattr(fields, "announce", lambda _widget, words, **_kw: announced.append(str(words)))

    bridge.setRecoveryCode(codes[0])
    bridge.submit()
    wait_until(qapp, lambda: bridge.phase == "app" and not window.session.busy)
    pump(qapp, 10)

    assert window.session.account is not None
    assert window.session.account["username"] == "recover_student"
    assert _snack_text(window) == ""
    assert bridge.statusLine == ""
    assert bridge.usernameProblem == ""
    assert bridge.passwordProblem == ""
    assert bridge.recoveryProblem == ""
    assert bridge.newPasswordProblem == ""
    assert not any("Wrong username or recovery code" in words for words in announced), announced


def test_signed_out_does_not_show_after_signing_back_in(
    qapp: QApplication, material_launches: LightLaunches, monkeypatch: pytest.MonkeyPatch
) -> None:
    window = material_launches.launch()
    bridge = account(window)
    create(qapp, window, "returning_student")
    through_recovery(qapp, window)
    skip_setup(qapp, window)
    sign_out(qapp, window)
    wait_until(qapp, lambda: not window.session.busy)
    pump(qapp, 5)
    assert _snack_text(window) == ""

    announced: list[str] = []
    monkeypatch.setattr(fields, "announce", lambda _widget, words, **_kw: announced.append(str(words)))

    fill(window, "returning_student", PASSWORD)
    bridge.submit()
    wait_until(qapp, lambda: bridge.phase == "app" and not window.session.busy)
    pump(qapp, 10)

    assert window.session.account is not None
    assert window.session.account["username"] == "returning_student"
    assert _snack_text(window) == ""
    assert bridge.statusLine == ""
    assert bridge.usernameProblem == ""
    assert bridge.passwordProblem == ""
    assert not any("Signed out" in words for words in announced), announced


def test_sign_in_clears_a_leftover_snackbar_without_announcing_it(
    qapp: QApplication, material_launches: LightLaunches, monkeypatch: pytest.MonkeyPatch
) -> None:
    window = material_launches.launch()
    bridge = account(window)
    create(qapp, window, "clean_snack_student")
    through_recovery(qapp, window)
    skip_setup(qapp, window)
    sign_out(qapp, window)
    pump(qapp, 5)

    assert window._material_page is not None
    window._material_page.bridge.note("Stale notice", action="UNDO")
    assert _snack_text(window) == "Stale notice"

    announced: list[str] = []
    monkeypatch.setattr(fields, "announce", lambda _widget, words, **_kw: announced.append(str(words)))

    fill(window, "clean_snack_student", PASSWORD)
    bridge.submit()
    wait_until(qapp, lambda: bridge.phase == "app" and not window.session.busy)
    pump(qapp, 10)

    assert _snack_text(window) == ""
    assert bridge.statusLine == ""
    assert not any("Stale notice" in words for words in announced), announced
