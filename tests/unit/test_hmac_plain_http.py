"""A client that signs requests over plain HTTP to a non-loopback host logs one warning.

The decision is made in the constructor both clients share, so the tables of URLs run on the sync client only.
``test_both_clients_name_the_urls_they_warn_about`` shows each client handing its URL arguments to that constructor.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

import pytest

from swgoh_comlink import SwgohComlink
from tests.unit.support import BASE_LOGGER, Client

KEYS = {"access_key": "pub_key", "secret_key": "priv_key"}


def _build_sync(**kwargs: Any) -> None:
    SwgohComlink(**kwargs).close()


def _plain_http_warnings(
    build: Callable[..., object], caplog: pytest.LogCaptureFixture, **kwargs: Any
) -> list[logging.LogRecord]:
    with caplog.at_level(logging.WARNING, logger=BASE_LOGGER):
        build(**kwargs)
    return [r for r in caplog.records if r.name == BASE_LOGGER and "plain HTTP" in r.getMessage()]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"url": "http://comlink.example.com:3000"},
        {"url": "http://comlink.example.com"},
        {"url": "HTTP://comlink.example.com:3000"},
        {"url": "http://192.168.1.10:3000"},
        {"url": "http://[2001:db8::1]:3000"},
        {"url": "http://128.0.0.1:3000"},
        {"url": "http://localhost.example.com:3000"},
        {"host": "comlink.internal"},
        {"url": "https://comlink.example.com", "stats_url": "http://stats.example.com:3223"},
    ],
    ids=lambda kwargs: next(iter(kwargs.values())),
)
def test_warns_for_plain_http_to_a_remote_host(caplog: pytest.LogCaptureFixture, kwargs: dict[str, str]) -> None:
    records = _plain_http_warnings(_build_sync, caplog, **KEYS, **kwargs)
    assert len(records) == 1
    assert records[0].levelno == logging.WARNING
    text = records[0].getMessage()
    assert "HMAC" in text
    assert "priv_key" not in text
    assert "pub_key" not in text


@pytest.mark.parametrize(
    ("kwargs", "named"),
    [
        pytest.param(
            {"url": "http://comlink.example.com:3000", "stats_url": "http://stats.example.com:3223"},
            "http://comlink.example.com:3000 and http://stats.example.com:3223",
            id="url-and-stats-url",
        ),
        pytest.param(
            {"host": "comlink.internal"},
            "http://comlink.internal:3000 and http://comlink.internal:3223",
            id="host",
        ),
    ],
)
def test_both_clients_name_the_urls_they_warn_about(
    make_comlink: Callable[..., Client], caplog: pytest.LogCaptureFixture, kwargs: dict[str, str], named: str
) -> None:
    """One warning names both URLs when both are remote."""
    records = _plain_http_warnings(make_comlink, caplog, **kwargs, **KEYS)
    assert len(records) == 1
    assert records[0].args == (named,)


def test_each_client_warns_once(caplog: pytest.LogCaptureFixture) -> None:
    assert len(_plain_http_warnings(_build_sync, caplog, url="http://comlink.example.com:3000", **KEYS)) == 1
    caplog.clear()
    assert len(_plain_http_warnings(_build_sync, caplog, url="http://comlink.example.com:3000", **KEYS)) == 1


@pytest.mark.parametrize(
    "url",
    [
        "http://localhost:3000",
        "http://LOCALHOST:3000",
        "http://localhost",
        "http://127.0.0.1:3000",
        "http://127.0.0.1",
        "http://127.10.20.30:3000",
        "http://[::1]:3000",
        "https://comlink.example.com",
        "https://comlink.example.com:8443",
        "https://192.168.1.10:3000",
    ],
)
def test_no_warning_for_loopback_or_https(caplog: pytest.LogCaptureFixture, url: str) -> None:
    assert _plain_http_warnings(_build_sync, caplog, url=url, **KEYS) == []


def test_no_warning_without_keys(caplog: pytest.LogCaptureFixture) -> None:
    assert _plain_http_warnings(_build_sync, caplog, url="http://comlink.example.com:3000") == []


def test_warns_for_env_keys(caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMLINK_ACCESS_KEY", "pub_key")
    monkeypatch.setenv("COMLINK_SECRET_KEY", "priv_key")
    assert len(_plain_http_warnings(_build_sync, caplog, url="http://comlink.example.com:3000")) == 1


def test_the_connection_is_not_blocked() -> None:
    client = SwgohComlink(url="http://comlink.example.com:3000", access_key="pub_key", secret_key="priv_key")
    assert client.hmac is True
    assert client.url_base == "http://comlink.example.com:3000"
    client.close()
