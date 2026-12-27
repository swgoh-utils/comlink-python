"""The clients' public signatures are visible to ``inspect``, IDEs and type checkers, and the package exports.

The ``assert_type`` calls are checked by ``ty``: if a signature is erased again (a constructor back to
``**kwargs`` or a decorated method back to ``Any``), type checking this file fails. Running one proves nothing,
so those with no other assertion beside them are in the ``TYPE_CHECKING`` block at the end.
"""

from __future__ import annotations

import inspect
import json
import warnings
from typing import TYPE_CHECKING, Any, assert_type

import pytest

import swgoh_comlink
import swgoh_comlink.exceptions
import swgoh_comlink.helpers
from swgoh_comlink import SwgohComlink, SwgohComlinkAsync, _base, wire
from swgoh_comlink._base import SwgohComlinkBase, param_alias
from swgoh_comlink.helpers import Unit, get_unit_from_skill
from tests.http_mock import HTTPMock
from tests.unit.support import URL, Client, close_client

ARENA_URL = f"{URL}/playerArena"


def _parameters(func: Any) -> list[tuple[str, inspect._ParameterKind, Any, Any]]:
    return [(p.name, p.kind, p.default, p.annotation) for p in inspect.signature(func).parameters.values()]


# ── Finding 1: the constructor signature ────────────────────────────────


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_constructor_parameters_match_the_base_class(cls: type[Client]) -> None:
    """A constructor parameter added in one place only fails here."""
    assert _parameters(cls.__init__) == _parameters(SwgohComlinkBase.__init__)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_constructor_signature_is_not_bare_kwargs(cls: type[Client]) -> None:
    kinds = {p.kind for p in inspect.signature(cls.__init__).parameters.values()}
    assert inspect.Parameter.VAR_KEYWORD not in kinds
    assert "url" in inspect.signature(cls).parameters


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_url_is_accepted_positionally(cls: type[Client]) -> None:
    client = cls("http://example.test:3100")
    assert client.url_base == "http://example.test:3100"
    await close_client(client)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_positional_order_is_the_base_class_order(cls: type[Client]) -> None:
    client = cls("http://a.test:1", "http://b.test:2", "pub", "priv", None, 4000, 4001, False, 12.5)
    assert (client.url_base, client.stats_url_base) == ("http://a.test:4000", "http://b.test:4001")
    assert (client.access_key, client.secret_key, client.hmac) == ("pub", "priv", True)
    assert (client.verify_ssl, client.version_cache_ttl) == (False, 12.5)
    await close_client(client)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_keywords_still_work(cls: type[Client]) -> None:
    client = cls(
        url="http://a.test:1",
        stats_url="http://b.test:2",
        host="c.test",
        port=5000,
        stats_port=5001,
        verify_ssl=False,
        version_cache_ttl=0,
        max_response_bytes=10,
        max_game_data_bytes=20,
    )
    assert (client.url_base, client.stats_url_base) == ("http://c.test:5000", "http://c.test:5001")
    assert (client.max_response_bytes, client.max_game_data_bytes) == (10, 20)
    await close_client(client)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_unknown_keyword_raises_type_error(cls: type[Client]) -> None:
    kwargs: dict[str, Any] = {"urll": "http://typo.test"}
    with pytest.raises(TypeError, match="urll"):
        cls(**kwargs)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_keyword_only_arguments_stay_keyword_only(cls: type[Client]) -> None:
    args: list[Any] = ["http://a.test:1", "http://b.test:2", None, None, None, None, None, True, 1.0, None]
    with pytest.raises(TypeError):
        cls(*args)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_subclass_forwarding_kwargs_still_works(cls: type[Client]) -> None:
    base: Any = cls  # a parametrized class; type checkers need a static base

    class Child(base):
        def __init__(self, **kwargs: Any) -> None:
            super().__init__(**kwargs)

    client = Child(url="http://child.test:3001", verify_ssl=False)
    assert (client.url_base, client.verify_ssl) == ("http://child.test:3001", False)
    await close_client(client)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_subclass_with_its_own_signature_still_works(cls: type[Client]) -> None:
    base: Any = cls  # a parametrized class; type checkers need a static base

    class Child(base):
        def __init__(self, server: str, *, insecure: bool = False) -> None:
            super().__init__(url=server, verify_ssl=not insecure)

    client = Child("http://child.test:3002", insecure=True)
    assert (client.url_base, client.verify_ssl) == ("http://child.test:3002", False)
    await close_client(client)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_legacy_backend_warning_blames_the_caller(monkeypatch: pytest.MonkeyPatch, cls: type[Client]) -> None:
    monkeypatch.setattr(_base, "BACKEND", "httpx")
    monkeypatch.setattr(_base, "LEGACY_REASON", "httpx2 is not installed")
    with pytest.warns(swgoh_comlink.SwgohComlinkDeprecationWarning) as record:
        client = cls("http://localhost:3000")
    assert [w.filename for w in record] == [__file__]
    await close_client(client)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_deprecated_env_var_warning_blames_the_caller(monkeypatch: pytest.MonkeyPatch, cls: type[Client]) -> None:
    monkeypatch.delenv("COMLINK_ACCESS_KEY", raising=False)
    monkeypatch.delenv("COMLINK_SECRET_KEY", raising=False)
    monkeypatch.setenv("ACCESS_KEY", "old_pub")
    monkeypatch.setenv("SECRET_KEY", "old_priv")
    # Whichever backend the suite runs on, only the environment variable warning is expected here.
    monkeypatch.setattr(_base, "BACKEND", "httpx2")
    with pytest.warns(swgoh_comlink.SwgohComlinkDeprecationWarning) as record:
        client = cls(verify_ssl=True)
    assert [w.filename for w in record] == [__file__]
    await close_client(client)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_warnings_through_a_user_subclass_blame_the_users_file(
    monkeypatch: pytest.MonkeyPatch, cls: type[Client]
) -> None:
    base: Any = cls  # a parametrized class; type checkers need a static base

    class Child(base):
        def __init__(self, **kwargs: Any) -> None:
            super().__init__(**kwargs)

    monkeypatch.setattr(_base, "BACKEND", "httpx")
    monkeypatch.setattr(_base, "LEGACY_REASON", "httpx2 is not installed")
    monkeypatch.delenv("COMLINK_ACCESS_KEY", raising=False)
    monkeypatch.delenv("COMLINK_SECRET_KEY", raising=False)
    monkeypatch.setenv("ACCESS_KEY", "old_pub")
    monkeypatch.setenv("SECRET_KEY", "old_priv")
    with warnings.catch_warnings(record=True) as record:
        warnings.simplefilter("always")
        client = Child()
    # The legacy backend warning and the environment variable warning.
    assert [w.category for w in record] == [swgoh_comlink.SwgohComlinkDeprecationWarning] * 2
    assert {w.filename for w in record} == {__file__}
    await close_client(client)


def test_class_docstring_documents_every_constructor_argument() -> None:
    names = [name for name in inspect.signature(SwgohComlinkBase.__init__).parameters if name != "self"]
    for cls in (SwgohComlink, SwgohComlinkAsync):
        doc = inspect.getdoc(cls) or ""
        missing = [name for name in names if f"{name} (" not in doc]
        assert missing == [], f"{cls.__name__} docstring does not document {missing}"


# ── Finding 2: param_alias keeps the decorated signature ────────────────


def test_param_alias_keeps_the_signature() -> None:
    def target(value: int, *, flag: bool = False) -> tuple[int, bool]:
        return value, flag

    wrapped = param_alias(param="flag", alias="legacyFlag")(target)
    assert inspect.signature(wrapped) == inspect.signature(target)
    assert_type(wrapped(1, flag=True), tuple[int, bool])
    legacy: dict[str, Any] = {"legacyFlag": True}
    with pytest.warns(swgoh_comlink.SwgohComlinkDeprecationWarning):
        assert wrapped(1, **legacy) == (1, True)


def test_param_alias_alias_wins_when_both_are_passed() -> None:
    def target(*, flag: bool = False) -> bool:
        return flag

    wrapped = param_alias(param="flag", alias="legacyFlag")(target)
    both: dict[str, Any] = {"flag": False, "legacyFlag": True}
    with pytest.warns(swgoh_comlink.SwgohComlinkDeprecationWarning):
        assert wrapped(**both) is True


def test_param_alias_does_not_touch_the_callers_dict() -> None:
    def target(**kwargs: Any) -> dict[str, Any]:
        return kwargs

    wrapped = param_alias(param="flag", alias="legacyFlag")(target)
    passed: dict[str, Any] = {"legacyFlag": True}
    with pytest.warns(swgoh_comlink.SwgohComlinkDeprecationWarning):
        assert wrapped(**passed) == {"flag": True}
    assert passed == {"legacyFlag": True}


@pytest.mark.parametrize(
    ("method", "alias", "param"),
    [
        ("get_guild", "includeRecent", "include_recent_guild_activity_info"),
        ("get_player_arena", "playerDetailsOnly", "player_details_only"),
    ],
)
@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_decorated_methods_show_their_real_parameters(cls: type[Client], method: str, alias: str, param: str) -> None:
    params = inspect.signature(getattr(cls, method)).parameters
    assert param in params
    assert alias not in params
    assert inspect.Parameter.VAR_KEYWORD not in {p.kind for p in params.values()}


# The snake_case older names (get_arena, get_player_arena_profile) are the decorated methods themselves:
# test_deprecation_warnings.py pins that for every one of them.
@pytest.mark.parametrize(
    ("alias_name", "method"),
    [
        ("getPlayerArena", "get_player_arena"),
        ("getPlayerArenaProfile", "get_player_arena"),
        ("getGuild", "get_guild"),
    ],
)
@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_camel_case_aliases_wrap_the_decorated_methods(cls: type[Client], alias_name: str, method: str) -> None:
    # A camelCase alias is a deprecated wrapper of the method (see test_deprecation_warnings.py).
    assert getattr(cls, alias_name).__wrapped__ is getattr(cls, method)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
async def test_alias_wins_over_the_real_parameter_on_the_client(http_mock: HTTPMock, cls: type[Client]) -> None:
    http_mock.add_response(url=ARENA_URL, json={}, is_reusable=True)
    client = cls()
    both: dict[str, Any] = {"player_details_only": False, "playerDetailsOnly": True}
    with pytest.warns(swgoh_comlink.SwgohComlinkDeprecationWarning):
        result = client.get_player_arena(allycode=123456789, **both)
    if inspect.isawaitable(result):
        await result
    request = http_mock.get_request(url=ARENA_URL)
    assert request is not None
    assert json.loads(request.content)["payload"]["playerDetailsOnly"] is True
    await close_client(client)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_unknown_keyword_on_a_decorated_method_raises(cls: type[Client]) -> None:
    client = cls()
    typo: dict[str, Any] = {"guild_idd": "g"}
    with pytest.raises(TypeError, match="guild_idd"):
        client.get_guild(**typo)
    if isinstance(client, SwgohComlink):
        client.close()


# ── Finding 3: __version__ ──────────────────────────────────────────────


def test_dunder_version_matches_version() -> None:
    assert swgoh_comlink.__version__ == swgoh_comlink.version
    assert isinstance(swgoh_comlink.version, str)
    assert "__version__" in swgoh_comlink.__all__
    assert "version" in swgoh_comlink.__all__


# ── Finding 4: exports ───────────────────────────────────────────────────


@pytest.mark.parametrize("name", swgoh_comlink.exceptions.__all__)
def test_every_exception_is_exported_from_the_package(name: str) -> None:
    assert getattr(swgoh_comlink, name) is getattr(swgoh_comlink.exceptions, name)
    assert name in swgoh_comlink.__all__


def test_package_all_names_resolve() -> None:
    assert [name for name in swgoh_comlink.__all__ if not hasattr(swgoh_comlink, name)] == []


def test_unit_is_exported_from_helpers() -> None:
    assert "Unit" in swgoh_comlink.helpers.__all__
    units = [{"baseId": "HERO", "nameKey": "UNIT_HERO", "skillReference": [{"skillId": "s1"}]}]
    found = get_unit_from_skill(units, "s1")
    assert_type(found, Unit | None)
    assert found == Unit(baseId="HERO", nameKey="UNIT_HERO")


# ── What type checkers see (checked by ty; never run) ────────────────────

# What these calls do when they run is tested where it can fail: the constructor arguments above, the request a
# legacy keyword sends in test_client_requests.py, and the warnings in test_deprecation_warnings.py.
if TYPE_CHECKING:

    def _typecheck_constructors() -> None:
        client = SwgohComlink("http://localhost:3000", verify_ssl=False, version_cache_ttl=1.5, max_response_bytes=1024)
        assert_type(client, SwgohComlink)
        assert_type(client.verify_ssl, bool)
        aio = SwgohComlinkAsync("http://localhost:3000", access_key=None, retry=None, limits=None)
        assert_type(aio, SwgohComlinkAsync)

    async def _typecheck_decorated_methods_and_their_aliases(sync: SwgohComlink, aio: SwgohComlinkAsync) -> None:
        """A method under ``param_alias``, and each older name of it, keeps its return type."""
        assert_type(sync.get_guild("g"), wire.Guild)
        assert_type(sync.getGuild("g"), wire.Guild)
        assert_type(await aio.get_guild("g"), wire.Guild)
        assert_type(await aio.getGuild("g"), wire.Guild)

        assert_type(sync.get_player_arena(allycode=123456789, player_details_only=True), wire.PlayerArenaProfile)
        assert_type(sync.get_arena(allycode=123456789), wire.PlayerArenaProfile)
        assert_type(sync.getPlayerArenaProfile(allycode=123456789), wire.PlayerArenaProfile)
        assert_type(await aio.get_player_arena(allycode=123456789), wire.PlayerArenaProfile)
        assert_type(await aio.get_player_arena_profile(allycode=123456789), wire.PlayerArenaProfile)
        assert_type(await aio.getPlayerArena(allycode=123456789), wire.PlayerArenaProfile)
