"""The sync and async example trees are maintained by hand; keep them in step.

Every script must exist in both trees unless it is on one of the two allow-lists below. Adding a script to
one tree only fails the test until it is mirrored or listed, with the reason it has no counterpart.
"""

from __future__ import annotations

from pathlib import Path

_EXAMPLES = Path(__file__).resolve().parents[2] / "examples"

# Scripts that only make sense with the async client (concurrency and streaming).
ASYNC_ONLY = frozenset(
    {
        "concurrent_requests.py",
        "streaming_guild_roster.py",
        "streaming_guild_roster_advanced.py",
    }
)

# Scripts that only exist for the sync client.
SYNC_ONLY = frozenset({"get_location_bundle_adv.py"})


def _scripts(tree: str) -> frozenset[str]:
    return frozenset(path.name for path in (_EXAMPLES / tree).glob("*.py"))


def _problems(
    async_scripts: frozenset[str],
    sync_scripts: frozenset[str],
    async_only: frozenset[str] = ASYNC_ONLY,
    sync_only: frozenset[str] = SYNC_ONLY,
) -> list[str]:
    """Describe every way the two trees and the allow-lists disagree; an empty list means parity."""
    both = async_scripts & sync_scripts
    return [
        *(
            f"{n} is only in examples/Async: mirror it or add it to ASYNC_ONLY"
            for n in sorted(async_scripts - sync_scripts - async_only)
        ),
        *(
            f"{n} is only in examples/Sync: mirror it or add it to SYNC_ONLY"
            for n in sorted(sync_scripts - async_scripts - sync_only)
        ),
        *(f"{n} is in both trees: remove it from ASYNC_ONLY" for n in sorted(async_only & both)),
        *(f"{n} is in both trees: remove it from SYNC_ONLY" for n in sorted(sync_only & both)),
        *(f"{n} is in ASYNC_ONLY but not in examples/Async: remove it" for n in sorted(async_only - async_scripts)),
        *(f"{n} is in SYNC_ONLY but not in examples/Sync: remove it" for n in sorted(sync_only - sync_scripts)),
    ]


def test_example_trees_are_in_parity() -> None:
    async_scripts, sync_scripts = _scripts("Async"), _scripts("Sync")
    assert async_scripts
    assert sync_scripts
    assert _problems(async_scripts, sync_scripts) == []


def test_a_script_added_to_one_tree_only_is_reported() -> None:
    async_scripts, sync_scripts = _scripts("Async"), _scripts("Sync")

    assert _problems(async_scripts | {"new_example.py"}, sync_scripts) == [
        "new_example.py is only in examples/Async: mirror it or add it to ASYNC_ONLY"
    ]
    assert _problems(async_scripts, sync_scripts | {"new_example.py"}) == [
        "new_example.py is only in examples/Sync: mirror it or add it to SYNC_ONLY"
    ]


def test_stale_allow_list_entries_are_reported() -> None:
    async_scripts, sync_scripts = _scripts("Async"), _scripts("Sync")

    assert _problems(async_scripts, sync_scripts | {"concurrent_requests.py"}) == [
        "concurrent_requests.py is in both trees: remove it from ASYNC_ONLY"
    ]
    assert _problems(async_scripts - {"streaming_guild_roster.py"}, sync_scripts) == [
        "streaming_guild_roster.py is in ASYNC_ONLY but not in examples/Async: remove it"
    ]
