"""Guard release identity and serialization, including an advanced checkout.

The workflow is read by its indentation, with comments dropped, so that a check names where a setting
sits (the checkout step, the workflow's top level) and a commented-out line does not satisfy it.
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import pytest

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/release.yml"

PINNED_REF = "ref: ${{ github.sha }}"
BUILT_SHA_OUTPUT = "sha: ${{ steps.version.outputs.sha }}"
RECORD_SHA = 'echo "sha=${sha}"'
TAG_TARGET = '--target "${{ needs.build.outputs.sha }}"'


def _lines(workflow: str) -> list[str]:
    """The workflow's lines without comments or blank lines."""
    stripped = (re.sub(r"(^|\s+)#.*$", "", line).rstrip() for line in workflow.splitlines())
    return [line for line in stripped if line]


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _block(lines: list[str], key: str, indent: int) -> list[str] | None:
    """The lines nested under ``key:`` at *indent* spaces, or ``None`` when no such key is there."""
    opening = re.compile(rf"^ {{{indent}}}{re.escape(key)}:")
    start = next((index for index, line in enumerate(lines) if opening.match(line)), None)
    if start is None:
        return None
    rest = lines[start + 1 :]
    end = next((index for index, line in enumerate(rest) if _indent(line) <= indent), len(rest))
    return rest[:end]


def _keys(lines: list[str], indent: int) -> list[str]:
    return [line.strip().split(":")[0] for line in lines if _indent(line) == indent and ":" in line]


def _steps(job: list[str]) -> list[list[str]]:
    """Each step of a job, as the step's own lines."""
    steps: list[list[str]] = []
    for line in _block(job, "steps", 4) or []:
        if line.startswith("      - "):
            steps.append([])
        if steps:
            steps[-1].append(line)
    return steps


def _problems(workflow: str) -> list[str]:
    """Everything about *workflow* that would let a release build, publish or tag the wrong commit."""
    lines = _lines(workflow)
    problems: list[str] = []
    jobs = _block(lines, "jobs", 0) or []
    job_blocks = {name: _block(jobs, name, 2) or [] for name in _keys(jobs, 2)}

    concurrency = _block(lines, "concurrency", 0)
    if concurrency is None:
        problems.append("no workflow-level concurrency group")
    elif "  cancel-in-progress: false" not in concurrency or not any(c.startswith("  group: ") for c in concurrency):
        problems.append("the workflow-level concurrency group can cancel a release in progress")
    problems += [
        f"job {name} sets its own concurrency" for name, job in job_blocks.items() if "concurrency" in _keys(job, 4)
    ]

    checkouts = [
        (name, step)
        for name, job in job_blocks.items()
        for step in _steps(job)
        if any("uses: actions/checkout@" in line for line in step)
    ]
    if "build" not in {name for name, _ in checkouts}:
        problems.append("the build job does not check the repository out")
    problems += [
        f"a checkout in job {name} is not pinned to the dispatched commit"
        for name, step in checkouts
        if [line.strip() for line in _block(step, "with", 8) or [] if line.strip().startswith("ref:")] != [PINNED_REF]
    ]

    build = job_blocks.get("build", [])
    if f"      {BUILT_SHA_OUTPUT}" not in (_block(build, "outputs", 4) or []):
        problems.append("the build job does not publish the commit it built")
    version_step = next((step for step in _steps(build) if "        id: version" in step), [])
    if RECORD_SHA not in {line.strip() for line in version_step} or not any(
        line.strip() == '} >> "$GITHUB_OUTPUT"' for line in version_step
    ):
        problems.append("the version step does not record the commit it read")

    targets = [
        line.strip().removesuffix("\\").strip()
        for line in job_blocks.get("tag-release", [])
        if line.strip().startswith("--target")
    ]
    if targets != [TAG_TARGET]:
        problems.append("the release is not tagged at the commit that was built")
    return problems


def test_release_pins_checkout_and_serializes_publish_and_tag() -> None:
    assert _problems(WORKFLOW.read_text()) == []


@pytest.mark.parametrize(
    ("old", "new", "problem"),
    [
        pytest.param(
            f"          {PINNED_REF}\n",
            f"          # {PINNED_REF}\n",
            "a checkout in job build is not pinned to the dispatched commit",
            id="pin-commented-out",
        ),
        pytest.param(
            PINNED_REF,
            "ref: ${{ github.ref_name }}",
            "a checkout in job build is not pinned to the dispatched commit",
            id="checkout-follows-the-branch",
        ),
        pytest.param(
            "\nconcurrency:\n", "\n# concurrency:\n", "no workflow-level concurrency group", id="no-concurrency-group"
        ),
        pytest.param(
            "  cancel-in-progress: false\n",
            "  cancel-in-progress: true\n",
            "the workflow-level concurrency group can cancel a release in progress",
            id="release-can-be-cancelled",
        ),
        pytest.param(
            "    name: Publish to PyPI\n",
            "    name: Publish to PyPI\n    concurrency: publish\n",
            "job pypi-publish sets its own concurrency",
            id="job-level-concurrency",
        ),
        pytest.param(
            f"      {BUILT_SHA_OUTPUT}\n", "", "the build job does not publish the commit it built", id="no-sha-output"
        ),
        pytest.param(
            f"            {RECORD_SHA}\n",
            f"            # {RECORD_SHA}\n",
            "the version step does not record the commit it read",
            id="sha-not-recorded",
        ),
        pytest.param(
            TAG_TARGET,
            '--target "${{ github.ref_name }}"',
            "the release is not tagged at the commit that was built",
            id="tag-follows-the-branch",
        ),
    ],
)
def test_release_checks_catch_a_broken_workflow(old: str, new: str, problem: str) -> None:
    """Each check is shown to fail: the real workflow, broken in one place, is reported."""
    workflow = WORKFLOW.read_text()
    assert workflow.count(old) == 1, "release.yml no longer spells this the way the case expects"
    assert _problems(workflow.replace(old, new)) == [problem]


def test_release_rejects_checkout_other_than_dispatched_commit(tmp_path: Path) -> None:
    workflow = WORKFLOW.read_text()
    match = re.search(r"          sha=.*\n          test .*\n", workflow)
    assert match is not None, "release.yml no longer contains the checkout identity guard"
    guard = match.group()
    # The developer's own git configuration (commit signing, hooks, templates) must not reach these commits.
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True, env=env)
    git = ["git", "-C", str(tmp_path), "-c", "user.name=Test", "-c", "user.email=test@example.invalid"]
    subprocess.run([*git, "commit", "--allow-empty", "-qm", "first"], check=True, env=env)
    first = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True, env=env).strip()
    env["GITHUB_SHA"] = first
    assert subprocess.run(["bash", "-ec", guard], cwd=tmp_path, env=env).returncode == 0
    subprocess.run([*git, "commit", "--allow-empty", "-qm", "second"], check=True, env=env)
    assert subprocess.run(["bash", "-ec", guard], cwd=tmp_path, env=env).returncode != 0
