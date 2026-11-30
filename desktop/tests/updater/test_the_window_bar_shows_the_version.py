"""The window bar names the version; a developer build's stamp day is on this computer's clock (J46)."""

from __future__ import annotations

import time

import pytest

from desktop.native import version


@pytest.fixture
def los_angeles(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("TZ", "America/Los_Angeles")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


def test_a_release_shows_its_number(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(version, "VERSION", "1.5.0")
    assert version.window_title() == "FlexWeek 1.5.0"


def test_a_developer_build_shows_its_day_on_this_computers_clock(
    monkeypatch: pytest.MonkeyPatch, los_angeles: None
) -> None:
    # 03:10 UTC on 1 Dec is the evening of 30 Nov in California; a flipped offset sign gives 1 Dec.
    monkeypatch.setattr(version, "VERSION", "1.5.0.202612010310")
    assert version.window_title() == "FlexWeek 1.5.0 (dev, 30 Nov)"
