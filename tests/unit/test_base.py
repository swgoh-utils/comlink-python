"""Tests for the SwgohComlinkBase class and related utilities in _base.py."""

from __future__ import annotations

import hashlib
import re
from json import dumps
from pathlib import Path
from typing import TYPE_CHECKING, Any, Self, assert_type, cast, get_type_hints

import pytest

from swgoh_comlink import SwgohComlink
from swgoh_comlink._base import _SENSITIVE_KEYS, SwgohComlinkBase, param_alias, sanitize_url
from swgoh_comlink.exceptions import SwgohComlinkDeprecationWarning, SwgohComlinkException, SwgohComlinkValueError
from swgoh_comlink.helpers import DataItems

if TYPE_CHECKING:
    from swgoh_comlink import SwgohComlinkAsync

# ── sanitize_url ─────────────────────────────────────────────────────────


class TestSanitizeUrl:
    def test_strips_trailing_slash(self):
        assert sanitize_url("http://localhost:3000/") == "http://localhost:3000"

    def test_http_url_unchanged(self):
        assert sanitize_url("http://localhost:3000") == "http://localhost:3000"

    def test_https_without_port_gets_443(self):
        assert sanitize_url("https://example.com") == "https://example.com:443"

    def test_https_with_port_unchanged(self):
        assert sanitize_url("https://example.com:8443") == "https://example.com:8443"

    def test_https_with_path_without_port(self):
        assert sanitize_url("https://gasapi.dev/comlink") == "https://gasapi.dev:443/comlink"

    def test_https_with_path_and_port_unchanged(self):
        assert sanitize_url("https://gasapi.dev:8443/comlink") == "https://gasapi.dev:8443/comlink"

    def test_http_with_path_unchanged(self):
        assert sanitize_url("http://localhost:3000/comlink") == "http://localhost:3000/comlink"

    def test_strips_multiple_trailing_slashes(self):
        assert sanitize_url("http://localhost:3000///") == "http://localhost:3000"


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


class TestConstructor:
    def test_host_override(self):
        client = SwgohComlink(host="192.168.1.1", port=4000, stats_port=4223)
        assert client.url_base == "http://192.168.1.1:4000"
        assert client.stats_url_base == "http://192.168.1.1:4223"
        client.close()

    def test_host_without_ports_uses_default_ports(self):
        client = SwgohComlink(host="192.168.1.1")
        assert client.url_base == "http://192.168.1.1:3000"
        assert client.stats_url_base == "http://192.168.1.1:3223"
        client.close()

    def test_port_without_host_replaces_url_port(self):
        client = SwgohComlink(port=3200)
        assert client.url_base == "http://localhost:3200"
        assert client.stats_url_base == "http://localhost:3223"
        client.close()

    def test_stats_port_without_host_replaces_stats_url_port(self):
        client = SwgohComlink(stats_url="http://stats.local:3223", stats_port=4223)
        assert client.url_base == "http://localhost:3000"
        assert client.stats_url_base == "http://stats.local:4223"
        client.close()

    def test_port_without_host_keeps_url_scheme_and_host(self):
        client = SwgohComlink(url="https://comlink.example.com", port=8443)
        assert client.url_base == "https://comlink.example.com:8443"
        client.close()

    def test_hmac_enabled_with_keys(self):
        client = SwgohComlink(access_key="pub", secret_key="priv")
        assert client.hmac is True
        assert client.access_key == "pub"
        assert client.secret_key == "priv"
        client.close()

    def test_hmac_disabled_without_keys(self):
        client = SwgohComlink()
        assert client.hmac is False
        client.close()

    def test_hmac_from_env(self, monkeypatch):
        monkeypatch.setenv("COMLINK_ACCESS_KEY", "env_pub")
        monkeypatch.setenv("COMLINK_SECRET_KEY", "env_priv")
        client = SwgohComlink()
        assert client.hmac is True
        assert client.access_key == "env_pub"
        assert client.secret_key == "env_priv"
        client.close()

    def test_verify_ssl_default(self):
        client = SwgohComlink()
        assert client.verify_ssl is True
        client.close()

    def test_verify_ssl_false(self):
        client = SwgohComlink(verify_ssl=False)
        assert client.verify_ssl is False
        client.close()


# ── HMAC header construction ─────────────────────────────────────────────


class TestHmacHeaders:
    def test_no_hmac_returns_empty_headers(self):
        client = SwgohComlink()
        headers = client._construct_request_headers("POST", "player", {"payload": {}})
        assert headers == {}
        client.close()

    def test_hmac_returns_auth_headers(self):
        client = SwgohComlink(access_key="mykey", secret_key="mysecret")
        headers = client._construct_request_headers("POST", "player", {"payload": {}})
        assert "Authorization" in headers
        assert "X-Date" in headers
        assert headers["Authorization"].startswith("HMAC-SHA256 Credential=mykey,Signature=")
        client.close()

    def test_hmac_with_no_payload(self):
        client = SwgohComlink(access_key="mykey", secret_key="mysecret")
        headers = client._construct_request_headers("GET", "enums")
        assert "Authorization" in headers
        assert "X-Date" in headers
        client.close()

    def test_hmac_signature_changes_with_endpoint(self):
        client = SwgohComlink(access_key="mykey", secret_key="mysecret")
        h1 = client._construct_request_headers("POST", "player")
        h2 = client._construct_request_headers("POST", "guild")
        sig1 = h1["Authorization"].split("Signature=")[1]
        sig2 = h2["Authorization"].split("Signature=")[1]
        assert sig1 != sig2
        client.close()

    def test_hmac_empty_payload_uses_empty_string(self, monkeypatch):
        """Verify empty payload is serialized as '""' not '{}' for comlink v4 compatibility (#51).

        This test validates the "after" behavior (empty string) matches and the
        "before" behavior (empty dict) would produce a different, incorrect signature.
        """
        import hmac as hmac_mod
        import time

        fixed_time = 1700000000.0
        monkeypatch.setattr(time, "time", lambda: fixed_time)

        client = SwgohComlink(access_key="mykey", secret_key="mysecret")
        headers = client._construct_request_headers("POST", "enums")
        actual_sig = headers["Authorization"].split("Signature=")[1]

        req_time = str(int(fixed_time * 1000))

        def _compute_sig(payload_string: str) -> str:
            hmac_obj = hmac_mod.new(key=b"mysecret", digestmod=hashlib.sha256)
            hmac_obj.update(req_time.encode())
            hmac_obj.update(b"POST")
            hmac_obj.update(b"/enums")
            payload_hash = hashlib.md5(payload_string.encode()).hexdigest()  # noqa: S324
            hmac_obj.update(payload_hash.encode())
            return hmac_obj.hexdigest()

        # "after" — comlink v4: empty body serialized as dumps("")
        expected_sig = _compute_sig(dumps(""))
        assert actual_sig == expected_sig

        # "before" — pre-v4: empty body serialized as dumps({})
        old_sig = _compute_sig(dumps({}))
        assert actual_sig != old_sig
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

    def test_with_items_string(self):
        payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0", items="ALL")
        assert payload["payload"]["items"] == "-1"
        assert "requestSegment" not in payload["payload"]

    # Python 3.15 stores DataItems.ALL as the union of every defined bit, not -1 (CPython gh-107538), but
    # every spelling of "all collections" must still reach Comlink as -1.
    @pytest.mark.parametrize(
        "items",
        [DataItems.ALL, "ALL", -1, "-1"],
        ids=["member", "name", "int", "numeric-string"],
    )
    def test_all_items_sent_as_minus_one(self, items):
        payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0", items=items)
        assert payload["payload"]["items"] == "-1"

    def test_with_items_flag_combination(self):
        payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0", items=DataItems.UNITS | DataItems.SKILL)
        assert payload["payload"]["items"] == str(2**37 | 4)

    def test_with_items_known_constant(self):
        payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0", items="SkillDefinitions")
        assert payload["payload"]["items"] == "4"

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

    def test_with_numeric_string_items(self):
        """Numeric strings (e.g. from str(int(IntFlag))) pass through as-is."""
        payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0", items="206196178989")
        assert payload["payload"]["items"] == "206196178989"
        assert "requestSegment" not in payload["payload"]

    def test_with_negative_numeric_string_items(self):
        """Negative numeric strings (e.g. '-1' for ALL) pass through as-is."""
        payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0", items="-1")
        assert payload["payload"]["items"] == "-1"
        assert "requestSegment" not in payload["payload"]


# ── _build_unit_stats_endpoint ───────────────────────────────────────────


class TestBuildUnitStatsEndpoint:
    def test_no_flags_no_language(self):
        assert SwgohComlinkBase._build_unit_stats_endpoint() == "api"

    def test_with_single_flag(self):
        result = SwgohComlinkBase._build_unit_stats_endpoint(flags=["calcGP"])
        assert result == "api?flags=calcGP"

    def test_with_multiple_flags(self):
        result = SwgohComlinkBase._build_unit_stats_endpoint(flags=["calcGP", "onlyGP"])
        assert "flags=calcGP,onlyGP" in result

    def test_with_language_only(self):
        result = SwgohComlinkBase._build_unit_stats_endpoint(language="eng_us")
        assert result == "api?language=eng_us"

    def test_with_flags_and_language(self):
        result = SwgohComlinkBase._build_unit_stats_endpoint(flags=["calcGP"], language="eng_us")
        assert "flags=calcGP" in result
        assert "language=eng_us" in result
        assert result.startswith("api?")

    def test_invalid_flags_raises(self):
        with pytest.raises(SwgohComlinkValueError, match="flags"):
            SwgohComlinkBase._build_unit_stats_endpoint(flags=["invalidFlag"])

    def test_non_list_flags_raises(self):
        with pytest.raises(SwgohComlinkValueError, match="flags"):
            SwgohComlinkBase._build_unit_stats_endpoint(flags=cast(Any, "calcGP"))


# ── _mask ─────────────────────────────────────────────────────────────────


class TestMask:
    def test_none_returns_none_string(self):
        assert SwgohComlinkBase._mask(None) == "None"

    def test_short_value_fully_hidden(self):
        assert SwgohComlinkBase._mask("abc") == "***"

    def test_exact_visible_length_fully_hidden(self):
        assert SwgohComlinkBase._mask("abcd") == "***"

    def test_longer_value_partially_shown(self):
        assert SwgohComlinkBase._mask("my_secret_key_value") == "my_s***"

    def test_custom_visible_count(self):
        assert SwgohComlinkBase._mask("my_secret_key_value", visible=2) == "my***"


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

    def test_repr_shows_url(self):
        client = SwgohComlink(url="http://myhost:9000")
        r = repr(client)
        assert "http://myhost:9000" in r
        client.close()

    @pytest.mark.parametrize(
        ("url", "shown"),
        [
            pytest.param("http://user:hunter2@myhost:9000", "http://myhost:9000", id="url-as-given"),
            pytest.param("https://user:hunter2@myhost", "https://myhost:443", id="port-filled-in"),
        ],
    )
    def test_repr_hides_url_credentials(self, url, shown):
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


# ── _build_game_data_payload with int items ─────────────────────────────


class TestBuildGameDataPayloadIntItems:
    def test_int_items_passed_as_string(self):
        payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0", items=42)
        assert payload["payload"]["items"] == "42"

    def test_intflag_arithmetic(self):
        # Simulate IntFlag result (just an int)
        combined = 2097151 | 68717379584
        payload = SwgohComlinkBase._build_game_data_payload(game_version="1.0", items=combined)
        assert payload["payload"]["items"] == str(combined)
