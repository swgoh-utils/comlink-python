"""Tests for the SwgohComlinkBase class and related utilities in _base.py."""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING, Any, Self, assert_type, get_type_hints

import pytest

from swgoh_comlink import SwgohComlink
from swgoh_comlink._base import _SENSITIVE_KEYS, SwgohComlinkBase, param_alias, sanitize_url
from swgoh_comlink.exceptions import SwgohComlinkDeprecationWarning, SwgohComlinkException, SwgohComlinkValueError
from swgoh_comlink.helpers import DataItems

if TYPE_CHECKING:
    from swgoh_comlink import SwgohComlinkAsync

# ── sanitize_url ─────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        pytest.param("http://localhost:3000/", "http://localhost:3000", id="strips-trailing-slash"),
        pytest.param("http://localhost:3000///", "http://localhost:3000", id="strips-every-trailing-slash"),
        pytest.param("http://localhost:3000", "http://localhost:3000", id="http-unchanged"),
        pytest.param("http://localhost:3000/comlink", "http://localhost:3000/comlink", id="http-with-path-unchanged"),
        pytest.param("https://example.com", "https://example.com:443", id="https-without-port-gets-443"),
        pytest.param("https://example.com:8443", "https://example.com:8443", id="https-with-port-unchanged"),
        pytest.param("https://gasapi.dev/comlink", "https://gasapi.dev:443/comlink", id="https-with-path-gets-443"),
        pytest.param(
            "https://gasapi.dev:8443/comlink",
            "https://gasapi.dev:8443/comlink",
            id="https-with-path-and-port-unchanged",
        ),
    ],
)
def test_sanitize_url(url: str, expected: str) -> None:
    assert sanitize_url(url) == expected


# ── param_alias ──────────────────────────────────────────────────────────


class TestParamAlias:
    def test_alias_is_translated(self):
        @param_alias(param="snake_case", alias="camelCase")
        def func(**kwargs):
            return kwargs

        with pytest.warns(SwgohComlinkDeprecationWarning, match="camelCase"):
            result = func(camelCase="value")
        assert result == {"snake_case": "value"}

    def test_original_param_passes_through(self):
        @param_alias(param="snake_case", alias="camelCase")
        def func(**kwargs):
            return kwargs

        result = func(snake_case="value")
        assert result == {"snake_case": "value"}

    def test_alias_not_present_passes_through(self):
        @param_alias(param="snake_case", alias="camelCase")
        def func(**kwargs):
            return kwargs

        result = func(other="value")
        assert result == {"other": "value"}


# ── SwgohComlinkBase direct instantiation ────────────────────────────────


class TestBaseDirectInstantiation:
    def test_only_subclasses_can_be_instantiated(self):
        with pytest.raises(TypeError, match="Only subclasses of 'SwgohComlinkBase' may be instantiated"):
            SwgohComlinkBase()

        class ChildSwgohClient(SwgohComlinkBase):
            pass

        assert isinstance(ChildSwgohClient(), ChildSwgohClient)

    def test_new_is_annotated_to_return_self(self):
        """Runtime twin of the static ``assert_type`` guard below."""
        assert get_type_hints(SwgohComlinkBase.__new__)["return"] == Self


# ── Constructor type inference (PR #98 regression guard) ─────────────────
#
# `SwgohComlinkBase.__new__` must return `Self` so that subclass constructor
# calls infer as the concrete subclass, not the base. Without this, type
# checkers reject subclass-only attribute access such as
# `SwgohComlink(...).get_player(...)`.
#
# The function below is intentionally never invoked at runtime — it lives
# under `if TYPE_CHECKING:` so the static type checker (mypy / ty) validates
# the `assert_type` calls without spinning up real httpx clients.

if TYPE_CHECKING:

    def _typecheck_constructor_returns_concrete_subclass() -> None:
        sync_client = SwgohComlink()
        assert_type(sync_client, SwgohComlink)
        # Subclass-only attribute access — must resolve without error.
        _ = sync_client.get_player

        async_client = SwgohComlinkAsync()
        assert_type(async_client, SwgohComlinkAsync)
        _ = async_client.get_player


# ── Constructor ──────────────────────────────────────────────────────────
#
# Checked on one client: both hand these arguments to the shared base constructor unchanged. Which keys switch
# signing on is in test_credential_env.py; verify_ssl is followed to the HTTP clients in test_client_requests.py.


@pytest.mark.parametrize(
    ("kwargs", "url_base", "stats_url_base"),
    [
        pytest.param(
            {"host": "192.168.1.1", "port": 4000, "stats_port": 4223},
            "http://192.168.1.1:4000",
            "http://192.168.1.1:4223",
            id="host-and-both-ports",
        ),
        pytest.param(
            {"host": "192.168.1.1"},
            "http://192.168.1.1:3000",
            "http://192.168.1.1:3223",
            id="host-alone-uses-the-default-ports",
        ),
        pytest.param({"port": 5000}, "http://localhost:5000", "http://localhost:3223", id="port-replaces-url-port"),
        pytest.param(
            {"stats_url": "http://stats.local:3223", "stats_port": 4223},
            "http://localhost:3000",
            "http://stats.local:4223",
            id="stats-port-replaces-stats-url-port",
        ),
        pytest.param(
            {"url": "https://comlink.example.com", "port": 8443},
            "https://comlink.example.com:8443",
            "http://localhost:3223",
            id="port-keeps-url-scheme-and-host",
        ),
    ],
)
def test_host_and_port_arguments(kwargs: dict[str, Any], url_base: str, stats_url_base: str) -> None:
    client = SwgohComlink(**kwargs)
    assert client.url_base == url_base
    assert client.stats_url_base == stats_url_base
    client.close()


# ── HMAC header construction ─────────────────────────────────────────────
#
# What a signed header holds is checked against the request as sent in test_client_requests.py.


class TestHmacHeaders:
    def test_no_hmac_returns_empty_headers(self):
        client = SwgohComlink()
        headers = client._construct_request_headers("POST", "player", {"payload": {}})
        assert headers == {}
        client.close()

    def test_hmac_without_secret_key_raises_library_error(self):
        # A runtime guard, not an assert: it must hold under ``python -O`` too.
        client = SwgohComlink(access_key="mykey", secret_key="mysecret")
        client.secret_key = None
        with pytest.raises(SwgohComlinkException, match="secret_key"):
            client._construct_request_headers("POST", "player")
        client.close()


# ── Runtime asserts (SEC-7) ──────────────────────────────────────────────


def test_src_asserts_are_only_commented_type_narrowing():
    """Runtime checks must not rely on ``assert``, which ``python -O`` strips."""
    src = Path(__file__).resolve().parents[2] / "src"
    offenders = [
        f"{path.relative_to(src)}:{number}: {line.strip()}"
        for path in sorted(src.rglob("*.py"))
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1)
        if re.match(r"\s*assert ", line) and "# type narrowing" not in line
    ]
    assert offenders == []


# ── _get_player_payload ──────────────────────────────────────────────────


class TestGetPlayerPayload:
    # The clients always pass enums, so only a direct call shows what it defaults to.
    def test_with_allycode(self):
        payload = SwgohComlinkBase._get_player_payload(allycode=123456789)
        assert payload == {"payload": {"allyCode": "123456789"}, "enums": False}

    def test_with_player_id(self):
        payload = SwgohComlinkBase._get_player_payload(player_id="abc-123")
        assert payload == {"payload": {"playerId": "abc-123"}, "enums": False}

    def test_player_id_takes_precedence(self):
        payload = SwgohComlinkBase._get_player_payload(allycode=123, player_id="abc-123")
        assert "playerId" in payload["payload"]
        assert "allyCode" not in payload["payload"]

    def test_with_enums(self):
        payload = SwgohComlinkBase._get_player_payload(allycode=123456789, enums=True)
        assert payload["enums"] is True

    def test_invalid_allycode_raises(self):
        with pytest.raises(SwgohComlinkValueError, match="9-digit"):
            SwgohComlinkBase._get_player_payload(allycode=12345)

    def test_no_args_raises(self):
        with pytest.raises(SwgohComlinkValueError, match="allycode"):
            SwgohComlinkBase._get_player_payload()


# ── _build_game_data_payload ─────────────────────────────────────────────


class TestBuildGameDataPayload:
    def test_default_payload(self):
        payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0")
        assert payload == {
            "payload": {
                "version": "1.0",
                "devicePlatform": "Android",
                "includePveUnits": True,
                "requestSegment": 0,
            },
            "enums": False,
        }

    @pytest.mark.parametrize(
        ("items", "sent"),
        [
            # Python 3.15 stores DataItems.ALL as the union of every defined bit, not -1 (CPython gh-107538), but
            # every spelling of "all collections" must still reach Comlink as -1.
            pytest.param(DataItems.ALL, "-1", id="all-member"),
            pytest.param("ALL", "-1", id="all-name"),
            pytest.param(-1, "-1", id="all-int"),
            pytest.param("-1", "-1", id="all-numeric-string"),
            pytest.param(DataItems.UNITS | DataItems.SKILL, "137438953476", id="flag-combination"),
            pytest.param(42, "42", id="plain-int"),
            # A large plain int, as arithmetic on flag values gives.
            pytest.param(2097151 | 68717379584, "68719476735", id="int-from-flag-arithmetic"),
            pytest.param("SkillDefinitions", "4", id="known-name"),
            # A numeric string, such as str(int(flags)), passes through as it is.
            pytest.param("206196178989", "206196178989", id="numeric-string"),
        ],
    )
    def test_items_are_sent_as_a_string_instead_of_a_segment(self, items: str | int | DataItems, sent: str) -> None:
        payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0", items=items)
        assert payload["payload"]["items"] == sent
        assert "requestSegment" not in payload["payload"]

    def test_with_items_unknown_string(self):
        with pytest.warns(SwgohComlinkDeprecationWarning, match="nonexistent"):
            payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0", items="nonexistent")
        assert payload["payload"]["items"] == "-1"

    def test_invalid_request_segment_raises(self):
        with pytest.raises(SwgohComlinkValueError, match="request_segment"):
            SwgohComlinkBase._build_game_data_payload(game_version="1.0", request_segment=5)

    def test_negative_request_segment_raises(self):
        with pytest.raises(SwgohComlinkValueError, match="request_segment"):
            SwgohComlinkBase._build_game_data_payload(game_version="1.0", request_segment=-1)

    def test_valid_request_segments(self):
        for seg in range(5):
            payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0", request_segment=seg)
            assert payload["payload"]["requestSegment"] == seg


# ── _build_unit_stats_endpoint ───────────────────────────────────────────
#
# Tested with the stats requests in test_client_requests.py.

# ── _mask ─────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("value", "kwargs", "masked"),
    [
        pytest.param(None, {}, "None", id="none"),
        pytest.param("abc", {}, "***", id="shorter-than-visible-is-hidden"),
        pytest.param("abcd", {}, "***", id="exactly-visible-is-hidden"),
        pytest.param("my_secret_key_value", {}, "my_s***", id="longer-shows-the-first-four"),
        pytest.param("my_secret_key_value", {"visible": 2}, "my***", id="custom-visible-count"),
    ],
)
def test_mask(value: str | None, kwargs: dict[str, int], masked: str) -> None:
    assert SwgohComlinkBase._mask(value, **kwargs) == masked


# ── __repr__ ──────────────────────────────────────────────────────────────


class TestRepr:
    def test_repr_masks_keys(self):
        client = SwgohComlink(access_key="public_key_123", secret_key="super_secret_456")
        r = repr(client)
        assert "super_secret_456" not in r
        assert "public_key_123" not in r
        assert "publ***" in r
        assert "supe***" in r
        client.close()

    def test_repr_no_keys(self):
        client = SwgohComlink()
        r = repr(client)
        assert "hmac=False" in r
        assert "access_key='None'" in r
        assert "secret_key='None'" in r
        client.close()

    @pytest.mark.parametrize(
        ("url", "shown"),
        [
            pytest.param("http://myhost:9000", "http://myhost:9000", id="no-credentials"),
            pytest.param("http://user:hunter2@myhost:9000", "http://myhost:9000", id="url-as-given"),
            pytest.param("https://user:hunter2@myhost", "https://myhost:443", id="port-filled-in"),
        ],
    )
    def test_repr_shows_the_url_without_credentials(self, url: str, shown: str) -> None:
        client = SwgohComlink(url=url)
        r = repr(client)
        assert f"url={shown!r}" in r
        assert "hunter2" not in r
        assert "user" not in r
        client.close()


# ── Sensitive key masking in logs ─────────────────────────────────────────


class TestSensitiveKeyMasking:
    def test_sensitive_keys_set_contains_expected(self):
        assert "secret_key" in _SENSITIVE_KEYS
        assert "access_key" in _SENSITIVE_KEYS


# ── Version property (read-only) ────────────────────────────────────────


class TestVersionProperty:
    def test_version_getter(self):
        client = SwgohComlink(url="http://localhost:3000")
        assert isinstance(client.version, str)
        assert len(client.version) > 0
        client.close()

    def test_version_setter_raises(self):
        client = SwgohComlink(url="http://localhost:3000")
        with pytest.raises(AttributeError, match="read-only"):
            client.version = "99.0.0"
        client.close()

    def test_version_deleter_raises(self):
        client = SwgohComlink(url="http://localhost:3000")
        with pytest.raises(AttributeError, match="read-only"):
            del client.version
        client.close()
