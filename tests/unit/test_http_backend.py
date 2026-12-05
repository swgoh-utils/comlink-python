"""Choosing the HTTP package (httpx2 or the deprecated httpx), its warnings, and ``limits`` conversion."""

from __future__ import annotations

import sys
import types
import warnings
from typing import Any

import httpx as legacy_httpx
import httpx2
import pytest

from swgoh_comlink import SwgohComlink, SwgohComlinkAsync, SwgohComlinkDeprecationWarning, _base, _http
from swgoh_comlink.exceptions import SwgohComlinkTypeError

on_httpx2 = pytest.mark.skipif(_http.BACKEND != "httpx2", reason="assumes the default httpx2 backend")


# ── _select ──────────────────────────────────────────────────────────────


@pytest.mark.parametrize("requested", [None, "", "httpx2"])
def test_httpx2_is_the_default(requested: str | None) -> None:
    assert _http._select(requested) == (httpx2, "httpx2", None)


def test_env_var_selects_legacy_httpx() -> None:
    module, backend, reason = _http._select("httpx")
    assert (module, backend) == (legacy_httpx, "httpx")
    assert reason == "SWGOH_COMLINK_HTTP_BACKEND=httpx is set"


def test_missing_httpx2_falls_back_to_httpx(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "httpx2", None)  # makes `import httpx2` raise ImportError
    assert _http._select(None) == (legacy_httpx, "httpx", "httpx2 is not installed")


def test_neither_package_installed_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "httpx2", None)
    monkeypatch.setitem(sys.modules, "httpx", None)
    with pytest.raises(ImportError):
        _http._select(None)


def test_invalid_backend_name_raises() -> None:
    with pytest.raises(ImportError, match="must be 'httpx2' or 'httpx', got 'requests'"):
        _http._select("requests")


def test_alias_httpx_counts_as_httpx2(monkeypatch: pytest.MonkeyPatch) -> None:
    """An application that called httpx2.alias_httpx() gets httpx2 under the httpx name: no legacy warning."""
    monkeypatch.setitem(sys.modules, "httpx", httpx2)
    assert _http._select("httpx") == (httpx2, "httpx2", None)


# ── the deprecation warning ──────────────────────────────────────────────


def _legacy(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(_base, "BACKEND", "httpx")
    monkeypatch.setattr(_base, "LEGACY_REASON", "httpx2 is not installed")


def test_warning_is_a_visible_future_warning() -> None:
    assert issubclass(SwgohComlinkDeprecationWarning, FutureWarning)


@pytest.mark.parametrize("cls", [SwgohComlink, SwgohComlinkAsync])
def test_legacy_backend_warns_at_the_callers_line(monkeypatch: pytest.MonkeyPatch, cls: type) -> None:
    _legacy(monkeypatch)
    with pytest.warns(
        SwgohComlinkDeprecationWarning, match=r"legacy 'httpx' package \(httpx2 is not installed\)"
    ) as rec:
        cls()
    assert len(rec) == 1
    assert rec[0].filename == __file__


def test_legacy_warning_points_past_an_in_package_subclass(monkeypatch: pytest.MonkeyPatch) -> None:
    _legacy(monkeypatch)
    sub = type("Sub", (SwgohComlink,), {"__module__": "swgoh_comlink.sub"})
    with pytest.warns(SwgohComlinkDeprecationWarning) as rec:
        sub()
    assert rec[0].filename == __file__


@on_httpx2
def test_default_backend_does_not_warn() -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("error", SwgohComlinkDeprecationWarning)
        SwgohComlink().close()


def test_default_filter_shows_the_warning_once_per_call_site(monkeypatch: pytest.MonkeyPatch) -> None:
    _legacy(monkeypatch)
    with warnings.catch_warnings(record=True) as rec:
        warnings.resetwarnings()
        warnings.simplefilter("default")
        for _ in range(3):
            SwgohComlink()  # one call site
    assert sum(issubclass(w.category, SwgohComlinkDeprecationWarning) for w in rec) == 1


# ── limits ───────────────────────────────────────────────────────────────


@on_httpx2
def test_httpx2_limits_pass_through_unchanged() -> None:
    limits = httpx2.Limits(max_connections=7)
    client = SwgohComlink(limits=limits)
    assert client.limits is limits
    client.close()


@on_httpx2
def test_legacy_limits_are_converted_with_a_warning() -> None:
    # The legacy package's type on purpose, so hidden from type checkers.
    legacy: Any = legacy_httpx.Limits(max_connections=7, max_keepalive_connections=3, keepalive_expiry=30.0)
    with pytest.warns(SwgohComlinkDeprecationWarning, match="pass httpx2.Limits instead") as rec:
        client = SwgohComlink(limits=legacy)
    assert rec[0].filename == __file__
    assert client.limits == httpx2.Limits(max_connections=7, max_keepalive_connections=3, keepalive_expiry=30.0)
    client.close()


def test_httpx2_limits_on_the_legacy_backend_convert_silently(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(_base, "httpx", legacy_httpx)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        converted = _base._coerce_limits(httpx2.Limits(keepalive_expiry=None))
    assert converted == legacy_httpx.Limits(keepalive_expiry=None)


@pytest.mark.parametrize("bad", [{"max_connections": 7}, 7, types.SimpleNamespace(max_connections=1)])
def test_other_limits_types_are_rejected(bad: Any) -> None:
    with pytest.raises(SwgohComlinkTypeError, match="limits must be an httpx2.Limits or None"):
        SwgohComlink(limits=bad)
