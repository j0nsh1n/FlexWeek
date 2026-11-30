"""Jonathan, 2026-11-24: CI runs on Depot for its parallel runners. GitHub Actions keeps what Depot
cannot run: CodeQL (its action looks up its own GitHub run) and the Windows installers (Depot has no
Windows runners). Jonathan, 2026-11-29: the checks (verify.yml) run on GitHub Actions again while
Depot's billing is sorted out, and so does the developer build from 2026-11-30. Nothing runs on
both, so a check is never paid for twice."""

from __future__ import annotations

import re

from desktop.tests.updater.release_workflows import LINUX, ROOT, WINDOWS


def _jobs(text: str) -> list[str]:
    return re.findall(r"(?m)^  ([a-z][a-z0-9_-]*):\n", text.split("\njobs:\n", 1)[1])


def test_github_actions_runs_codeql_the_checks_the_dev_build_and_the_windows_release() -> None:
    names = sorted(path.name for path in (ROOT / ".github/workflows").glob("*.y*ml"))
    assert names == ["codeql.yml", "dev-build.yml", "release-windows.yml", "verify.yml"]
    for name in ("verify.yml", "dev-build.yml"):
        text = (ROOT / ".github/workflows" / name).read_text(encoding="utf-8")
        runners = re.findall(r"(?m)^\s*runs-on: (\S+)", text)
        assert runners and not any(runner.startswith("depot-") for runner in runners), (name, runners)
    assert _jobs(WINDOWS.read_text(encoding="utf-8")) == ["windows"]


def test_depot_runs_the_linux_release() -> None:
    names = sorted(path.name for path in (ROOT / ".depot/workflows").glob("*.y*ml"))
    assert names == ["release-linux.yml"]
    assert _jobs(LINUX.read_text(encoding="utf-8")) == ["linux"]
    for path in (ROOT / ".depot/workflows").glob("*.y*ml"):
        runners = re.findall(r"(?m)^\s*runs-on: (\S+)", path.read_text(encoding="utf-8"))
        assert runners and all(runner.startswith("depot-") for runner in runners), (path.name, runners)


def test_a_developer_build_release_skips_the_windows_installers() -> None:
    """Each developer build is published as a release (tag dev, and dev-<sha> for the ones kept), which
    used to start the Windows job only for its tag check to fail and leave a red mark on main. Version
    tags (v1.5.1), hand runs and pull requests still build."""
    job = WINDOWS.read_text(encoding="utf-8").split("\n  windows:\n", 1)[1].split("\n    steps:\n", 1)[0]
    conditions = re.findall(r"(?m)^    if: (.+)$", job)
    assert conditions == ["github.event_name != 'release' || startsWith(github.event.release.tag_name, 'v')"]


def test_ci_runs_the_phone_unit_tests() -> None:
    """Nothing ran the phone tests in CI until 2026-11-25, so two that failed in the evening stayed red on
    main."""
    verify = (ROOT / ".github/workflows/verify.yml").read_text(encoding="utf-8")
    assert "android" in _jobs(verify)
    job = verify.split("\n  android:\n", 1)[1]
    step = r"(?m)^        working-directory: android\n        run: \./gradlew --no-daemon testDebugUnitTest$"
    assert re.search(step, job)
