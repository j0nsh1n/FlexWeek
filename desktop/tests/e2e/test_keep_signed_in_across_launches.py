"""Keep me signed in, across launches of the app on one database, each with its own client, as the app
starts, so a kept session has to work for a launch it was not issued by.
"""

from __future__ import annotations

import contextlib
import stat
from collections.abc import Iterator
from pathlib import Path

import pytest
from PySide6.QtCore import QStandardPaths
from PySide6.QtWidgets import QApplication

from backend.storage import initialize
from desktop.native.kept import KeptSession
from desktop.native.window import NativeWindow
from desktop.tests.logic_support import past_recovery, past_setup, sign_up
from desktop.tests.logic_support import sign_in as signed_in
from desktop.tests.material_support import page_showing
from desktop.tests.waiting import wait_until

PASSWORD = "a-long-test-password"
TOKEN_LIKE = "A" * 43


@pytest.fixture(scope="module")
def qapp() -> Iterator[QApplication]:
    QStandardPaths.setTestModeEnabled(True)
    application = QApplication.instance() or QApplication(["flexweek-keep-signed-in-test"])
    yield application


def page(window: NativeWindow) -> str:
    return page_showing(window)


class Launches:
    """Launches of the app against one database, closed at the end."""

    def __init__(self, qapp: QApplication, folder: Path) -> None:
        self.qapp = qapp
        self.database = folder / "flexweek.db"
        initialize(self.database)
        self.kept = KeptSession(folder / "signed-in" / "flexweek.json")
        self.windows: list[NativeWindow] = []

    def launch(self) -> NativeWindow:
        window = NativeWindow(self.database, kept=self.kept)
        window.show()
        self.windows.append(window)
        return window

    def quit(self, window: NativeWindow) -> None:
        """The app closing: the window goes, nothing is signed out."""
        window.hide()
        self.qapp.processEvents()

    def close(self) -> None:
        for window in self.windows:
            with contextlib.suppress(RuntimeError):
                window.session.client.reset()
            window.hide()


@pytest.fixture()
def launches(qapp: QApplication, tmp_path: Path) -> Iterator[Launches]:
    made = Launches(qapp, tmp_path)
    yield made
    made.close()


def card(qapp: QApplication, window: NativeWindow):  # noqa: ANN201
    wait_until(qapp, lambda: window._account_bridge() is not None)
    return window._account_bridge()


def create_account(qapp: QApplication, window: NativeWindow, name: str, *, keep: bool = True) -> None:
    card(qapp, window).setKeepSignedIn(keep)
    sign_up(qapp, window, name, PASSWORD)
    past_recovery(qapp, window)
    past_setup(qapp, window)


def sign_in(qapp: QApplication, window: NativeWindow, name: str, *, keep: bool = True) -> None:
    card(qapp, window).setKeepSignedIn(keep)
    signed_in(qapp, window, name, PASSWORD)
    wait_until(qapp, lambda: page(window) == "materialPage" and not window.session.busy)


def on_sign_in(window: NativeWindow) -> bool:
    bridge = window._account_bridge()
    return bridge is not None and bridge.phase == "sign-in" and window.session.account is None


def opens_on_sign_in(qapp: QApplication, window: NativeWindow) -> bool:
    # The kept session is tried on the first turn of the event loop and answered by a worker.
    wait_until(qapp, lambda: not window.session.busy)
    for _ in range(20):
        qapp.processEvents()
    return on_sign_in(window)




def test_a_kept_session_opens_the_week_at_the_next_launch(qapp: QApplication, launches: Launches) -> None:
    window = launches.launch()
    create_account(qapp, window, "kept_student")
    assert launches.kept.token() is not None
    assert stat.S_IMODE(launches.kept.path.stat().st_mode) == 0o600
    launches.quit(window)

    later = launches.launch()
    wait_until(qapp, lambda: page(later) == "materialPage" and not later.session.busy)
    assert later.session.account is not None
    assert later.session.account["username"] == "kept_student"


def test_nothing_is_kept_when_the_box_is_cleared(qapp: QApplication, launches: Launches) -> None:
    window = launches.launch()
    create_account(qapp, window, "shared_computer", keep=False)
    assert launches.kept.token() is None
    launches.quit(window)
    assert opens_on_sign_in(qapp, launches.launch())


def test_signing_in_without_it_forgets_a_session_kept_before(qapp: QApplication, launches: Launches) -> None:
    """A launch that could not reach its server leaves the kept session in place and shows the card."""
    window = launches.launch()
    create_account(qapp, window, "changed_mind")
    window.session.logout()
    wait_until(qapp, lambda: on_sign_in(window) and not window.session.busy)
    launches.kept.keep(TOKEN_LIKE)
    sign_in(qapp, window, "changed_mind", keep=False)
    assert launches.kept.token() is None


def test_resetting_the_password_with_the_box_cleared_keeps_nothing(
    qapp: QApplication, launches: Launches
) -> None:
    window = launches.launch()
    bridge = card(qapp, window)
    bridge.setKeepSignedIn(False)
    codes = sign_up(qapp, window, "forgot_it", PASSWORD)
    past_recovery(qapp, window)
    past_setup(qapp, window)
    window.session.logout()
    wait_until(qapp, lambda: on_sign_in(window) and not window.session.busy)
    assert launches.kept.token() is None
    # Signing out reopens the sign-in screen, which starts ticked again.
    assert bridge.keepSignedIn is True

    bridge.setKeepSignedIn(False)
    bridge.showReset()
    assert bridge.keepSignedIn is False
    bridge.setUsername("forgot_it")
    bridge.setRecoveryCode(codes[0])
    bridge.setNewPassword(PASSWORD + "-2")
    bridge.submit()
    wait_until(qapp, lambda: bridge.phase == "app" and not window.session.busy)
    assert window.session.account is not None
    assert launches.kept.token() is None
    launches.quit(window)
    assert opens_on_sign_in(qapp, launches.launch())


def test_an_untick_on_sign_in_carries_to_create_account_and_nothing_is_kept(
    qapp: QApplication, launches: Launches
) -> None:
    window = launches.launch()
    bridge = card(qapp, window)
    bridge.showSignIn()
    bridge.setKeepSignedIn(False)
    bridge.showCreate()
    assert bridge.keepSignedIn is False
    sign_up(qapp, window, "carried_over", PASSWORD)
    past_recovery(qapp, window)
    past_setup(qapp, window)
    assert launches.kept.token() is None


def test_log_out_forgets_it(qapp: QApplication, launches: Launches) -> None:
    window = launches.launch()
    create_account(qapp, window, "signs_out")
    window.session.logout()
    wait_until(qapp, lambda: on_sign_in(window) and not window.session.busy)
    assert launches.kept.token() is None
    launches.quit(window)
    assert opens_on_sign_in(qapp, launches.launch())


def test_the_recovery_codes_are_seen_before_anything_is_kept(qapp: QApplication, launches: Launches) -> None:
    """Kept at registration, quitting on the codes page would open the week next time, and the codes
    would never be shown again."""
    window = launches.launch()
    sign_up(qapp, window, "quits_early", PASSWORD)
    assert launches.kept.token() is None
    launches.quit(window)
    assert opens_on_sign_in(qapp, launches.launch())


def test_a_session_the_server_ended_falls_back_to_sign_in(qapp: QApplication, launches: Launches) -> None:
    launches.kept.keep(TOKEN_LIKE)
    window = launches.launch()
    assert opens_on_sign_in(qapp, window)
    assert launches.kept.token() is None, "a dead session is not tried again at every launch"
    assert "sign in" in window._account_bridge().statusLine.lower()


def test_a_new_password_keeps_the_new_session(qapp: QApplication, launches: Launches) -> None:
    """Changing the password replaces the session, and the kept one stops working."""
    window = launches.launch()
    create_account(qapp, window, "new_password")
    before = launches.kept.token()
    window.session.change_password(PASSWORD, PASSWORD + "-2")
    wait_until(qapp, lambda: not window.session.busy and window.session.message == "Password replaced.")
    assert launches.kept.token() not in {None, before}
    launches.quit(window)
    later = launches.launch()
    wait_until(qapp, lambda: page(later) == "materialPage" and not later.session.busy)
    assert later.session.account is not None and later.session.account["username"] == "new_password"


def test_a_kept_file_that_is_not_a_session_is_ignored(tmp_path: Path) -> None:
    kept = KeptSession(tmp_path / "kept.json")
    kept.path.write_text('{"token": "abc; Path=/; flexweek_session=other"}')
    assert kept.token() is None
    kept.path.write_text("not json")
    assert kept.token() is None
    with pytest.raises(ValueError):
        kept.keep("bad token\r\nSet-Cookie: x")
