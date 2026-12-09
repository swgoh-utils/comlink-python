"""Spellings removed in v3 warn with ``SwgohComlinkDeprecationWarning`` when they are used, blaming the caller.

The ``assert_type`` calls are checked by ``ty``: an alias keeps the full signature and return type of its target.
"""

from __future__ import annotations

import asyncio
import inspect
import os
import subprocess
import sys
import textwrap
import typing
import warnings
from collections.abc import AsyncIterator, Iterator
from pathlib import Path
from types import CoroutineType
from typing import TYPE_CHECKING, Any, assert_type

import pytest

import swgoh_comlink
from swgoh_comlink import SwgohComlink, SwgohComlinkAsync, SwgohComlinkDeprecationWarning, wire
from swgoh_comlink.exceptions import SwgohComlinkValueError
from swgoh_comlink.migrate._rules import CAMEL_CASE_METHODS
from swgoh_comlink.migrate._scanner import scan_directory
from tests.http_mock import HTTPMock

Client = SwgohComlink | SwgohComlinkAsync

URL = "http://localhost:3000"
PLAYER_URL = f"{URL}/player"
ARENA_URL = f"{URL}/playerArena"
GUILD_URL = f"{URL}/guild"
ALLYCODE = 123456789

SNAKE_CASE_DUPLICATES = {
    "get_localization_bundle": "get_localization",
    "get_metadata": "get_game_metadata",
    "get_arena": "get_player_arena",
    "get_player_arena_profile": "get_player_arena",
    "get_gac_leaderboard": "get_leaderboard",
}

CLIENTS = pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync], ids=["sync", "async"])


@pytest.fixture
def recorded() -> Iterator[list[warnings.WarningMessage]]:
    """Every warning raised inside the test body, whatever the active filters."""
    with warnings.catch_warnings(record=True) as record:
        warnings.simplefilter("always")
        yield record


def _deprecations(record: list[warnings.WarningMessage]) -> list[warnings.WarningMessage]:
    """The v3 removal warnings of *record*, leaving out the legacy backend's construction warning."""
    return [
        w for w in record if issubclass(w.category, SwgohComlinkDeprecationWarning) and "httpx" not in str(w.message)
    ]


def _next_line() -> int:
    """The number of the line after the one that calls this."""
    return sys._getframe(1).f_lineno + 1


async def _close(client: Client) -> None:
    if isinstance(client, SwgohComlinkAsync):
        await client.aclose()
    else:
        client.close()


@pytest.fixture(params=[SwgohComlink, SwgohComlinkAsync], ids=["sync", "async"])
async def client(request: pytest.FixtureRequest) -> AsyncIterator[Any]:
    """A client built outside the test body, so its construction warnings are not recorded there."""
    built = request.param(URL)
    yield built
    await _close(built)


def test_the_aliases_are_the_ones_the_clients_define() -> None:
    for cls in (SwgohComlink, SwgohComlinkAsync):
        camel = {name for name in dir(cls) if name.startswith("get") and name[3:4].isupper()}
        assert camel == set(CAMEL_CASE_METHODS)
        assert len(camel) == 17


# ── Part 1: camelCase method aliases ────────────────────────────────────


@pytest.mark.parametrize(("alias", "target"), sorted(CAMEL_CASE_METHODS.items()))
async def test_alias_warns_then_calls_the_target_with_the_same_arguments(
    client: Client, recorded: list[warnings.WarningMessage], monkeypatch: pytest.MonkeyPatch, alias: str, target: str
) -> None:
    calls: list[tuple[tuple[Any, ...], dict[str, Any]]] = []
    result = object()

    def fake(*args: Any, **kwargs: Any) -> object:
        calls.append((args, kwargs))
        return result

    monkeypatch.setattr(client, target, fake)
    assert getattr(client, alias)(1, "two", key=3) is result
    assert calls == [((1, "two"), {"key": 3})]
    [warning] = _deprecations(recorded)
    assert str(warning.message) == f"{alias}() is deprecated and will be removed in v3; use {target}() instead."
    assert warning.category is SwgohComlinkDeprecationWarning
    assert warning.filename == __file__


async def test_alias_raises_what_the_target_raises(client: Client, recorded: list[warnings.WarningMessage]) -> None:
    with pytest.raises(SwgohComlinkValueError, match="allycode"):
        result = client.getPlayer()
        if inspect.isawaitable(result):
            await result
    assert len(_deprecations(recorded)) == 1


async def test_alias_returns_the_targets_result(client: Client, http_mock: HTTPMock) -> None:
    http_mock.add_response(url=PLAYER_URL, json={"name": "p"}, is_reusable=True)
    with pytest.warns(SwgohComlinkDeprecationWarning, match="getPlayer"):
        result = client.getPlayer(allycode=ALLYCODE)
    assert (await result if inspect.isawaitable(result) else result) == {"name": "p"}


@CLIENTS
@pytest.mark.parametrize(("name", "target"), sorted(SNAKE_CASE_DUPLICATES.items()))
async def test_snake_case_duplicates_are_the_same_function_and_do_not_warn(
    cls: type[Client], recorded: list[warnings.WarningMessage], name: str, target: str
) -> None:
    assert getattr(cls, name) is getattr(cls, target)
    assert _deprecations(recorded) == []


async def test_the_real_name_does_not_warn(
    client: Client, http_mock: HTTPMock, recorded: list[warnings.WarningMessage]
) -> None:
    http_mock.add_response(url=PLAYER_URL, json={"name": "p"}, is_reusable=True)
    result = client.get_player(allycode=ALLYCODE)
    if inspect.isawaitable(result):
        await result
    assert _deprecations(recorded) == []


async def test_async_alias_warns_when_called_not_when_awaited(
    http_mock: HTTPMock, recorded: list[warnings.WarningMessage]
) -> None:
    http_mock.add_response(url=PLAYER_URL, json={"name": "p"}, is_reusable=True)
    client = SwgohComlinkAsync(URL)
    line = _next_line()
    coroutine = client.getPlayer(allycode=ALLYCODE)
    [warning] = _deprecations(recorded)
    assert (warning.filename, warning.lineno) == (__file__, line)
    assert await coroutine == {"name": "p"}
    assert len(_deprecations(recorded)) == 1
    await client.aclose()


async def test_alias_through_gather_and_create_task_blames_the_caller(
    http_mock: HTTPMock, recorded: list[warnings.WarningMessage]
) -> None:
    http_mock.add_response(url=PLAYER_URL, json={"name": "p"}, is_reusable=True)
    client = SwgohComlinkAsync(URL)
    results = await asyncio.gather(client.getPlayer(allycode=ALLYCODE), client.getPlayer(player_id="p1"))
    task = asyncio.create_task(client.getPlayer(allycode=ALLYCODE))
    assert [*results, await task] == [{"name": "p"}] * 3
    assert [w.filename for w in _deprecations(recorded)] == [__file__] * 3
    await client.aclose()


@CLIENTS
async def test_alias_called_from_a_user_subclass_blames_the_users_file(
    cls: type[Client], http_mock: HTTPMock, recorded: list[warnings.WarningMessage]
) -> None:
    http_mock.add_response(url=PLAYER_URL, json={"name": "p"}, is_reusable=True)
    base: Any = cls  # a parametrized class; type checkers need a static base

    class UserClient(base):
        def fetch(self) -> Any:
            return self.getPlayer(allycode=ALLYCODE)

    client = UserClient(URL)
    result = client.fetch()
    if inspect.isawaitable(result):
        result = await result
    assert result == {"name": "p"}
    assert [w.filename for w in _deprecations(recorded)] == [__file__]
    await _close(client)


@CLIENTS
async def test_alias_called_from_a_subclass_inside_the_package_blames_its_caller(
    cls: type[Client], monkeypatch: pytest.MonkeyPatch, recorded: list[warnings.WarningMessage]
) -> None:
    in_package = os.path.join(os.path.dirname(swgoh_comlink.__file__), "_subclass_under_test.py")
    source = "class Child(Parent):\n    def fetch(self):\n        return self.getPlayer(1)\n"
    namespace: dict[str, object] = {"Parent": cls}
    exec(compile(source, in_package, "exec"), namespace)
    child: Any = namespace["Child"]
    client = child(URL)
    monkeypatch.setattr(client, "get_player", lambda *args: args)
    assert client.fetch() == (1,)
    assert [w.filename for w in _deprecations(recorded)] == [__file__]
    await _close(client)


@CLIENTS
async def test_alias_follows_a_subclass_override(cls: type[Client], recorded: list[warnings.WarningMessage]) -> None:
    base: Any = cls  # a parametrized class; type checkers need a static base

    class Overriding(base):
        def get_player(self, *args: Any, **kwargs: Any) -> Any:
            return ("override", args, kwargs)

    client = Overriding(URL)
    assert client.getPlayer(ALLYCODE, enums=True) == ("override", (ALLYCODE,), {"enums": True})
    assert len(_deprecations(recorded)) == 1
    await _close(client)


@CLIENTS
@pytest.mark.parametrize(("alias", "target"), sorted(CAMEL_CASE_METHODS.items()))
def test_alias_introspection(cls: type[Client], alias: str, target: str) -> None:
    attribute = getattr(cls, alias)
    method = getattr(cls, target)
    assert attribute.__wrapped__ is method
    assert inspect.unwrap(attribute) is inspect.unwrap(method)
    assert inspect.signature(attribute) == inspect.signature(method)
    assert attribute.__name__ == alias
    assert attribute.__qualname__ == f"{cls.__name__}.{alias}"
    assert f"Deprecated alias of ``{target}()``" in (attribute.__doc__ or "")
    assert inspect.iscoroutinefunction(attribute) == inspect.iscoroutinefunction(method)


@CLIENTS
@pytest.mark.parametrize(("alias", "target"), sorted(CAMEL_CASE_METHODS.items()))
def test_alias_annotations_are_the_targets(cls: type[Client], alias: str, target: str) -> None:
    attribute = getattr(cls, alias)
    method = getattr(cls, target)
    assert typing.get_type_hints(attribute) == typing.get_type_hints(method) != {}
    assert inspect.get_annotations(attribute) == inspect.get_annotations(method) != {}
    assert attribute.__module__ == method.__module__ == cls.__module__


def test_async_alias_is_a_coroutine_function_on_every_supported_python() -> None:
    assert inspect.iscoroutinefunction(SwgohComlinkAsync.getPlayer)
    assert inspect.iscoroutinefunction(SwgohComlinkAsync(URL).getVersion)
    assert not inspect.iscoroutinefunction(SwgohComlink.getPlayer)


def test_bound_alias_signature_drops_self(client: Client) -> None:
    assert inspect.signature(client.getPlayer) == inspect.signature(client.get_player)


if TYPE_CHECKING:

    async def _typecheck_aliases_keep_the_target_signature(sync: SwgohComlink, aio: SwgohComlinkAsync) -> None:
        assert_type(sync.getPlayer(allycode=ALLYCODE), wire.PlayerProfile)
        assert_type(sync.getGuild("g", include_recent_guild_activity_info=True), wire.Guild)
        assert_type(sync.getVersion(refresh=True), dict[str, Any])
        assert_type(sync.getEvents(), wire.Events)
        assert_type(aio.getPlayer(allycode=ALLYCODE), CoroutineType[Any, Any, wire.PlayerProfile])
        assert_type(await aio.getPlayer(allycode=ALLYCODE), wire.PlayerProfile)
        assert_type(await aio.getPlayerArena(allycode=ALLYCODE, player_details_only=True), wire.PlayerArenaProfile)
        assert_type(await aio.getEvents(), wire.Events)
        assert_type(await aio.getEvents(enums=True), dict[str, list[Any]])


# ── Part 2: camelCase keyword aliases ───────────────────────────────────


@pytest.mark.parametrize(
    ("method", "alias", "param", "url"),
    [
        ("get_player_arena", "playerDetailsOnly", "player_details_only", ARENA_URL),
        ("get_guild", "includeRecent", "include_recent_guild_activity_info", GUILD_URL),
    ],
)
async def test_keyword_alias_warns_at_the_call(
    client: Client,
    http_mock: HTTPMock,
    recorded: list[warnings.WarningMessage],
    method: str,
    alias: str,
    param: str,
    url: str,
) -> None:
    http_mock.add_response(url=url, json={"guild": {}}, is_reusable=True)
    args: dict[str, Any] = {"allycode": ALLYCODE} if method == "get_player_arena" else {"guild_id": "g"}
    line = _next_line()
    result = getattr(client, method)(**args, **{alias: True})
    [warning] = _deprecations(recorded)
    assert (warning.filename, warning.lineno) == (__file__, line)
    message = str(warning.message)
    assert f"{alias}=" in message
    assert f"{param}=" in message
    assert "v3" in message
    if inspect.isawaitable(result):
        await result
    assert len(_deprecations(recorded)) == 1

    real = getattr(client, method)(**args, **{param: True})
    if inspect.isawaitable(real):
        await real
    assert len(_deprecations(recorded)) == 1


async def test_two_deprecated_spellings_give_two_warnings_at_the_caller(
    client: Client, http_mock: HTTPMock, recorded: list[warnings.WarningMessage]
) -> None:
    http_mock.add_response(url=ARENA_URL, json={}, is_reusable=True)
    legacy: dict[str, Any] = {"playerDetailsOnly": True}
    result = client.getPlayerArena(allycode=ALLYCODE, **legacy)
    if inspect.isawaitable(result):
        await result
    deprecations = _deprecations(recorded)
    assert [w.filename for w in deprecations] == [__file__] * 2
    assert any("getPlayerArena()" in str(w.message) for w in deprecations)
    assert any("playerDetailsOnly=" in str(w.message) for w in deprecations)


# ── Part 3: the credential warning uses the package's warning class ─────


@pytest.fixture
def legacy_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("COMLINK_ACCESS_KEY", "COMLINK_SECRET_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("ACCESS_KEY", "old_pub")
    monkeypatch.setenv("SECRET_KEY", "old_priv")


@pytest.mark.usefixtures("legacy_credentials")
def test_credential_warning_is_a_swgoh_comlink_deprecation_warning(recorded: list[warnings.WarningMessage]) -> None:
    SwgohComlink(URL).close()
    [warning] = [w for w in _deprecations(recorded) if "HMAC" in str(w.message)]
    assert warning.category is SwgohComlinkDeprecationWarning
    assert issubclass(warning.category, FutureWarning)
    assert not issubclass(warning.category, DeprecationWarning)
    assert warning.filename == __file__


def test_credential_warning_is_shown_by_default_from_an_imported_module(tmp_path: Path) -> None:
    """A ``DeprecationWarning`` raised for code outside ``__main__`` is hidden by default; this one is not."""
    (tmp_path / "user_module.py").write_text(
        textwrap.dedent(
            f"""
            from swgoh_comlink import SwgohComlink

            def build():
                SwgohComlink({URL!r}).close()
            """
        )
    )
    env = {key: value for key, value in os.environ.items() if not key.startswith("COMLINK_")}
    env.update(ACCESS_KEY="old_pub", SECRET_KEY="old_priv")
    env.pop("PYTHONWARNINGS", None)
    completed = subprocess.run(
        [sys.executable, "-c", "import user_module; user_module.build()"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "SwgohComlinkDeprecationWarning: Reading HMAC keys from ACCESS_KEY and SECRET_KEY" in completed.stderr
    assert "user_module.py" in completed.stderr


# ── Part 5: the examples use the supported names ────────────────────────


def test_examples_call_no_deprecated_alias() -> None:
    examples = Path(__file__).resolve().parents[2] / "examples"
    findings = scan_directory(examples)
    assert [f for f in findings if f.rule.id in {"DEP050", "DEP051", "DEP052", "DEP060"}] == []
