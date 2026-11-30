"""Jonathan, 2026-11-30: every workflow runs on GitHub Actions. CI ran on Depot from 2026-11-24 for its
parallel runners; measured on main, a full check run took about 20 minutes on both, so it moved back.
A Depot runner or a .depot/ folder coming back would split CI over two services again."""

from __future__ import annotations

import re

from desktop.tests.updater.release_workflows import LINUX, ROOT, WINDOWS

DEV_RELEASES_SKIP = "github.event_name != 'release' || startsWith(github.event.release.tag_name, 'v')"


def _jobs(text: str) -> list[str]:
    return re.findall(r"(?m)^  ([a-z][a-z0-9_-]*):\n", text.split("\njobs:\n", 1)[1])


def test_github_actions_runs_every_workflow() -> None:
    names = sorted(path.name for path in (ROOT / ".github/workflows").glob("*.y*ml"))
    assert names == ["codeql.yml", "dev-build.yml", "release-linux.yml", "release-windows.yml", "verify.yml"]
    assert not (ROOT / ".depot").exists()
    for path in (ROOT / ".github/workflows").glob("*.y*ml"):
        runners = re.findall(r"(?m)^\s*runs-on: (\S+)", path.read_text(encoding="utf-8"))
        assert runners and not any(runner.startswith("depot-") for runner in runners), (path.name, runners)
    assert _jobs(WINDOWS.read_text(encoding="utf-8")) == ["windows"]
    assert _jobs(LINUX.read_text(encoding="utf-8")) == ["linux"]


def test_publishing_a_release_builds_both_downloads() -> None:
    for path in (WINDOWS, LINUX):
        text = path.read_text(encoding="utf-8")
        assert re.search(r"(?m)^on:\n  release:\n    types: \[published\]\n", text), path.name


def test_a_developer_build_release_skips_the_installers_and_downloads() -> None:
    """Each developer build is published as a release (tag dev, and dev-<sha> for the ones kept), which
    used to start the Windows job only for its tag check to fail and leave a red mark on main. Version
    tags (v1.5.1), hand runs and pull requests still build."""
    for path, job in ((WINDOWS, "windows"), (LINUX, "linux")):
        head = path.read_text(encoding="utf-8").split(f"\n  {job}:\n", 1)[1].split("\n    steps:\n", 1)[0]
        conditions = re.findall(r"(?m)^    if: (.+)$", head)
        assert conditions == [DEV_RELEASES_SKIP], path.name


def test_ci_runs_the_phone_unit_tests() -> None:
    """Nothing ran the phone tests in CI until 2026-11-25, so two that failed in the evening stayed red on
    main."""
    verify = (ROOT / ".github/workflows/verify.yml").read_text(encoding="utf-8")
    assert "android" in _jobs(verify)
    job = verify.split("\n  android:\n", 1)[1]
    step = r"(?m)^        working-directory: android\n        run: \./gradlew --no-daemon testDebugUnitTest$"
    assert re.search(step, job)
