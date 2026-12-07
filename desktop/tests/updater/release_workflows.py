"""The release packages are built by two GitHub Actions workflows, one for the Windows installers and
one for the Linux downloads (split on 2026-11-24, when the Linux one moved to Depot CI until
2026-11-30). Tests that check both jobs read them as one text."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WINDOWS = ROOT / ".github/workflows/release-windows.yml"
LINUX = ROOT / ".github/workflows/release-linux.yml"


def release_text() -> str:
    return WINDOWS.read_text(encoding="utf-8") + "\n" + LINUX.read_text(encoding="utf-8")
