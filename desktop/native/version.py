"""What version of FlexWeek this is.

An app that cannot say what it is cannot tell whether a release is newer than
itself, so this is the one place the number lives in the source. The installers
take their version from the git tag at release time; a test keeps this constant
and the newest CHANGELOG heading in step, so the two cannot drift.
"""

from __future__ import annotations

import flexweek_engine  # type: ignore[import-untyped]

from backend import clock

VERSION = "1.5.0"
# The developer-build stamps both lines in its build.
CHANNEL = "release"


def parse(value: str) -> tuple[int, ...] | None:
    """A release number as numbers, or None when it is not one.

    Tolerates a leading v, because GitHub tags carry one and release names do not.
    Anything with a suffix (1.2.3-rc1) is refused rather than guessed at: ordering
    pre-releases correctly is a problem this app does not need to have.
    """
    found = flexweek_engine.update_parse_version(value)
    if found is None:
        return None
    return tuple(found)


def is_newer(candidate: str, current: str = VERSION) -> bool:
    """Whether candidate is a release later than current. False if either is unreadable,
    so a tag this build cannot parse never triggers an update."""
    return flexweek_engine.update_is_newer(candidate, current)


def window_title() -> str:
    """What the window bar says: the name and a version short enough to read there."""
    # The engine works out the offset from UTC from the two reads of the same clock.
    return flexweek_engine.views_window_title(
        VERSION, int(clock.seconds()), clock.now().isoformat(timespec="seconds")
    )
