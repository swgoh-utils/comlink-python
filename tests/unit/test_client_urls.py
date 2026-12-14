"""The base URLs a client builds from ``url``, ``stats_url``, ``host``, ``port`` and ``stats_port``, and what it rejects.

The shared base class builds and checks the URLs and both clients pass their arguments to it unchanged, so the
tables run on the sync client. The two ``test_async_client_...`` tests show the async client gets the same result.
"""

from __future__ import annotations

import ipaddress
from typing import Any

import pytest

from swgoh_comlink import SwgohComlink, SwgohComlinkAsync
from swgoh_comlink._http import httpx
from swgoh_comlink.exceptions import SwgohComlinkValueError
from tests.http_mock import HTTPMock
from tests.unit.support import Call, MakeComlink, kwargs_id

UrlRow = tuple[dict[str, Any], str, str]


def _bases(**kwargs: Any) -> tuple[str, str]:
    """The base URLs of a client built with only *kwargs*, so the constructor's own defaults apply."""
    with SwgohComlink(**kwargs) as client:
        return client.url_base, client.stats_url_base


# ── Base URLs ───────────────────────────────────────────────────────────

# Every combination below constructed before URL checking was added, and gave these exact base URLs.
UNCHANGED_URLS: list[UrlRow] = [
    ({"url": "http://localhost:3000"}, "http://localhost:3000", "http://localhost:3223"),
    ({"url": "http://localhost:3000", "port": 4000}, "http://localhost:4000", "http://localhost:3223"),
    ({"url": "http://localhost:3000/"}, "http://localhost:3000", "http://localhost:3223"),
    ({"url": "http://localhost:3000/", "port": 4000}, "http://localhost:4000", "http://localhost:3223"),
    ({"url": "http://localhost:3000//"}, "http://localhost:3000", "http://localhost:3223"),
    ({"url": "http://localhost:3000//", "port": 4000}, "http://localhost:4000", "http://localhost:3223"),
    ({"url": "http://localhost"}, "http://localhost", "http://localhost:3223"),
    ({"url": "http://localhost", "port": 4000}, "http://localhost:4000", "http://localhost:3223"),
    ({"url": "http://localhost/"}, "http://localhost", "http://localhost:3223"),
    ({"url": "http://localhost/", "port": 4000}, "http://localhost:4000", "http://localhost:3223"),
    ({"url": "http://example.com/comlink"}, "http://example.com/comlink", "http://localhost:3223"),
    ({"url": "http://example.com/comlink", "port": 4000}, "http://example.com:4000/comlink", "http://localhost:3223"),
    ({"url": "http://example.com/comlink/"}, "http://example.com/comlink", "http://localhost:3223"),
    ({"url": "http://example.com/comlink/", "port": 4000}, "http://example.com:4000/comlink", "http://localhost:3223"),
    ({"url": "http://example.com:8080/comlink/"}, "http://example.com:8080/comlink", "http://localhost:3223"),
    (
        {"url": "http://example.com:8080/comlink/", "port": 4000},
        "http://example.com:4000/comlink",
        "http://localhost:3223",
    ),
    ({"url": "https://example.com"}, "https://example.com:443", "http://localhost:3223"),
    ({"url": "https://example.com", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "https://example.com/"}, "https://example.com:443", "http://localhost:3223"),
    ({"url": "https://example.com/", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "https://example.com:8443"}, "https://example.com:8443", "http://localhost:3223"),
    ({"url": "https://example.com:8443", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "https://example.com:8443/"}, "https://example.com:8443", "http://localhost:3223"),
    ({"url": "https://example.com:8443/", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "https://example.com/comlink"}, "https://example.com:443/comlink", "http://localhost:3223"),
    ({"url": "https://example.com/comlink", "port": 4000}, "https://example.com:4000/comlink", "http://localhost:3223"),
    ({"url": "https://example.com/comlink/"}, "https://example.com:443/comlink", "http://localhost:3223"),
    (
        {"url": "https://example.com/comlink/", "port": 4000},
        "https://example.com:4000/comlink",
        "http://localhost:3223",
    ),
    ({"url": "https://EXAMPLE.com"}, "https://example.com:443", "http://localhost:3223"),
    ({"url": "https://EXAMPLE.com", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "https://example.com:443"}, "https://example.com:443", "http://localhost:3223"),
    ({"url": "https://example.com:443", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "HTTP://EXAMPLE.COM:3000"}, "HTTP://EXAMPLE.COM:3000", "http://localhost:3223"),
    ({"url": "HTTP://EXAMPLE.COM:3000", "port": 4000}, "http://example.com:4000", "http://localhost:3223"),
    ({"url": "HTTP://example.com"}, "HTTP://example.com", "http://localhost:3223"),
    ({"url": "HTTP://example.com", "port": 4000}, "http://example.com:4000", "http://localhost:3223"),
    ({"url": "HTTPS://example.com"}, "HTTPS://example.com", "http://localhost:3223"),
    ({"url": "HTTPS://example.com", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "HTTPS://example.com:8443"}, "HTTPS://example.com:8443", "http://localhost:3223"),
    ({"url": "HTTPS://example.com:8443", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "Https://example.com"}, "Https://example.com", "http://localhost:3223"),
    ({"url": "Https://example.com", "port": 4000}, "https://example.com:4000", "http://localhost:3223"),
    ({"url": "http://127.0.0.1:3000"}, "http://127.0.0.1:3000", "http://localhost:3223"),
    ({"url": "http://127.0.0.1:3000", "port": 4000}, "http://127.0.0.1:4000", "http://localhost:3223"),
    ({"url": "http://[::1]:3000"}, "http://[::1]:3000", "http://localhost:3223"),
    ({"url": "http://[::1]:3000/"}, "http://[::1]:3000", "http://localhost:3223"),
    ({"url": "https://[::1]:8443"}, "https://[::1]:8443", "http://localhost:3223"),
    ({"url": "http://[::1]"}, "http://[::1]", "http://localhost:3223"),
    ({"url": "http://user:pw@example.com:3000"}, "http://user:pw@example.com:3000", "http://localhost:3223"),
    (
        {"url": "http://user:pw@example.com:3000", "port": 4000},
        "http://user:pw@example.com:4000",
        "http://localhost:3223",
    ),
    ({"url": "https://user:pw@example.com"}, "https://user:pw@example.com:443", "http://localhost:3223"),
    ({"url": "https://user:pw@example.com", "port": 4000}, "https://user:pw@example.com:4000", "http://localhost:3223"),
    ({"url": "https://user:pw@example.com:8443"}, "https://user:pw@example.com:8443", "http://localhost:3223"),
    (
        {"url": "https://user:pw@example.com:8443", "port": 4000},
        "https://user:pw@example.com:4000",
        "http://localhost:3223",
    ),
    ({"url": "http://example.com?x=1"}, "http://example.com?x=1", "http://localhost:3223"),
    ({"url": "http://example.com?x=1", "port": 4000}, "http://example.com:4000?x=1", "http://localhost:3223"),
    ({"url": "http://example.com/#frag"}, "http://example.com/#frag", "http://localhost:3223"),
    ({"url": "http://example.com/#frag", "port": 4000}, "http://example.com:4000/#frag", "http://localhost:3223"),
    ({"url": "  http://example.com", "port": 4000}, "http://example.com:4000", "http://localhost:3223"),
    ({"url": "http://example.com:3000/a/b/"}, "http://example.com:3000/a/b", "http://localhost:3223"),
    ({"url": "http://example.com:3000/a/b/", "port": 4000}, "http://example.com:4000/a/b", "http://localhost:3223"),
    ({"stats_url": "http://localhost:3223"}, "http://localhost:3000", "http://localhost:3223"),
    ({"stats_url": "http://localhost:3223", "stats_port": 4001}, "http://localhost:3000", "http://localhost:4001"),
    # stats_url is not checked, so values that construct today keep constructing.
    ({"stats_url": "localhost:3223"}, "http://localhost:3000", "localhost:3223"),
    ({"stats_url": "localhost:3223", "stats_port": 4001}, "http://localhost:3000", "localhost://None:4001/3223"),
    ({"stats_url": ""}, "http://localhost:3000", ""),
    ({"stats_url": "", "stats_port": 4001}, "http://localhost:3000", "//None:4001"),
    ({"stats_url": "ftp://x"}, "http://localhost:3000", "ftp://x"),
    ({"stats_url": "ftp://x", "stats_port": 4001}, "http://localhost:3000", "ftp://x:4001"),
    ({"stats_url": "https://stats.example.com"}, "http://localhost:3000", "https://stats.example.com:443"),
    (
        {"stats_url": "https://user:pw@stats.example.com"},
        "http://localhost:3000",
        "https://user:pw@stats.example.com:443",
    ),
    (
        {"stats_url": "http://user:pw@stats.example.com:3223", "stats_port": 4001},
        "http://localhost:3000",
        "http://user:pw@stats.example.com:4001",
    ),
    # An "@" in the password stays part of the password, and an IPv6 host keeps its brackets.
    ({"url": "https://user:p%40w@[::1]"}, "https://user:p%40w@[::1]:443", "http://localhost:3223"),
    ({"url": "https://user@example.com"}, "https://user@example.com:443", "http://localhost:3223"),
    (
        {"stats_url": "https://stats.example.com", "stats_port": 4001},
        "http://localhost:3000",
        "https://stats.example.com:4001",
    ),
    ({"stats_url": "http://[::1]:3223"}, "http://localhost:3000", "http://[::1]:3223"),
    ({"stats_url": "HTTPS://stats.example.com/"}, "http://localhost:3000", "HTTPS://stats.example.com"),
    (
        {"stats_url": "HTTPS://stats.example.com/", "stats_port": 4001},
        "http://localhost:3000",
        "https://stats.example.com:4001",
    ),
    # With host, each port is its default or the one given, whatever the host: all four combinations run on one
    # host, and the other kinds of host run with no port and with both.
    ({"host": "example.com"}, "http://example.com:3000", "http://example.com:3223"),
    ({"host": "example.com", "stats_port": 4001}, "http://example.com:3000", "http://example.com:4001"),
    ({"host": "example.com", "port": 4000}, "http://example.com:4000", "http://example.com:3223"),
    ({"host": "example.com", "port": 4000, "stats_port": 4001}, "http://example.com:4000", "http://example.com:4001"),
    ({"host": "127.0.0.1"}, "http://127.0.0.1:3000", "http://127.0.0.1:3223"),
    ({"host": "127.0.0.1", "port": 4000, "stats_port": 4001}, "http://127.0.0.1:4000", "http://127.0.0.1:4001"),
    ({"host": "[::1]"}, "http://[::1]:3000", "http://[::1]:3223"),
    ({"host": "[::1]", "port": 4000, "stats_port": 4001}, "http://[::1]:4000", "http://[::1]:4001"),
    ({"host": "EXAMPLE.com"}, "http://EXAMPLE.com:3000", "http://EXAMPLE.com:3223"),
    ({"host": "EXAMPLE.com", "port": 4000, "stats_port": 4001}, "http://EXAMPLE.com:4000", "http://EXAMPLE.com:4001"),
    # host replaces url outright, so an unusable url is ignored rather than rejected.
    ({"host": "example.com", "url": "nonsense"}, "http://example.com:3000", "http://example.com:3223"),
]

IPV6_URLS: list[UrlRow] = [
    ({"host": "::1"}, "http://[::1]:3000", "http://[::1]:3223"),
    ({"host": "::1", "port": 4000, "stats_port": 4001}, "http://[::1]:4000", "http://[::1]:4001"),
    ({"host": "fe80::1"}, "http://[fe80::1]:3000", "http://[fe80::1]:3223"),
    ({"host": "2001:db8::5", "port": 4000}, "http://[2001:db8::5]:4000", "http://[2001:db8::5]:3223"),
    ({"url": "http://[::1]:3000", "port": 4000}, "http://[::1]:4000", "http://localhost:3223"),
    ({"url": "https://[::1]:8443/", "port": 4000}, "https://[::1]:4000", "http://localhost:3223"),
    ({"url": "https://[::1]"}, "https://[::1]:443", "http://localhost:3223"),
    ({"stats_url": "http://[::1]:3223", "stats_port": 4001}, "http://localhost:3000", "http://[::1]:4001"),
    ({"stats_url": "https://[::1]"}, "http://localhost:3000", "https://[::1]:443"),
]


@pytest.mark.parametrize(
    ("kwargs", "url_base", "stats_url_base"), UNCHANGED_URLS, ids=[kwargs_id(row[0]) for row in UNCHANGED_URLS]
)
def test_url_bases_are_unchanged(kwargs: dict[str, Any], url_base: str, stats_url_base: str) -> None:
    assert _bases(**kwargs) == (url_base, stats_url_base)


@pytest.mark.parametrize(
    ("kwargs", "url_base", "stats_url_base"), IPV6_URLS, ids=[kwargs_id(row[0]) for row in IPV6_URLS]
)
def test_ipv6_urls_are_bracketed(kwargs: dict[str, Any], url_base: str, stats_url_base: str) -> None:
    assert _bases(**kwargs) == (url_base, stats_url_base)


@pytest.mark.parametrize(
    ("host", "url_base", "stats_url_base"),
    [
        (ipaddress.IPv4Address("127.0.0.1"), "http://127.0.0.1:3000", "http://127.0.0.1:3223"),
        (ipaddress.IPv6Address("::1"), "http://[::1]:3000", "http://[::1]:3223"),
        (ipaddress.ip_address("fe80::1"), "http://[fe80::1]:3000", "http://[fe80::1]:3223"),
        (123, "http://123:3000", "http://123:3223"),
    ],
    ids=["ipv4-address", "ipv6-address", "ipv6-ip-address", "int"],
)
def test_non_string_host_is_formatted(host: object, url_base: str, stats_url_base: str) -> None:
    assert _bases(host=host) == (url_base, stats_url_base)


async def test_ipv6_host_reaches_the_bracketed_url(make_comlink: MakeComlink, call: Call, http_mock: HTTPMock) -> None:
    http_mock.add_response(url="http://[::1]:3000/player", json={"name": "p"})
    assert await call(make_comlink(host="::1"), "get_player", allycode=123456789) == {"name": "p"}


# One row for each argument the async client has to pass on: url and port, stats_url and stats_port, host.
@pytest.mark.parametrize(
    ("kwargs", "url_base", "stats_url_base"),
    [
        pytest.param(
            {"url": "https://example.com/comlink/", "port": 4000},
            "https://example.com:4000/comlink",
            "http://localhost:3223",
            id="url-and-port",
        ),
        pytest.param(
            {"stats_url": "https://stats.example.com", "stats_port": 4001},
            "http://localhost:3000",
            "https://stats.example.com:4001",
            id="stats_url-and-stats_port",
        ),
        pytest.param(
            {"host": "::1", "port": 4000, "stats_port": 4001},
            "http://[::1]:4000",
            "http://[::1]:4001",
            id="host-and-both-ports",
        ),
    ],
)
async def test_async_client_builds_the_same_bases(kwargs: dict[str, Any], url_base: str, stats_url_base: str) -> None:
    async with SwgohComlinkAsync(**kwargs) as client:
        assert (client.url_base, client.stats_url_base) == (url_base, stats_url_base)


# ── Rejected URLs ───────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("url", "suggestion"),
    [
        ("localhost:3000", "http://localhost:3000"),
        ("example.com", "http://example.com"),
        ("localhost", "http://localhost"),
    ],
)
def test_url_without_scheme_is_rejected_with_a_suggestion(url: str, suggestion: str) -> None:
    with pytest.raises(SwgohComlinkValueError) as info:
        SwgohComlink(url=url)
    message = str(info.value)
    assert repr(url) in message
    assert message.endswith(f" If the scheme is missing, pass '{suggestion}'.")


@pytest.mark.parametrize("url", ["ftp://example.com", "http://", "http:///path", "", "/path", "  http://example.com"])
def test_url_without_http_scheme_or_host_is_rejected(url: str) -> None:
    with pytest.raises(SwgohComlinkValueError, match="^url must be an http or https URL with a host") as info:
        SwgohComlink(url=url)
    assert repr(url) in str(info.value)
    assert "If the scheme is missing" not in str(info.value)


def test_url_with_port_but_no_scheme_is_rejected() -> None:
    with pytest.raises(SwgohComlinkValueError, match="'localhost:3000'"):
        SwgohComlink(url="localhost:3000", port=4000)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"url": "http://example.com:abc"},
        {"stats_url": "http://stats.example.com:abc"},
        {"host": "example.com:3000"},
        {"url": "http://[::1"},
    ],
    ids=kwargs_id,
)
def test_invalid_url_raises_value_error(kwargs: dict[str, Any]) -> None:
    with pytest.raises(SwgohComlinkValueError, match="is not a valid URL") as info:
        SwgohComlink(**kwargs)
    assert isinstance(info.value.__cause__, httpx.InvalidURL)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"url": "http://[::1", "port": 3000},
        {"stats_url": "http://user:s3cret@[::1", "stats_port": 5},
    ],
    ids=kwargs_id,
)
def test_a_port_override_on_an_unreadable_url_raises_the_library_error(kwargs: dict[str, Any]) -> None:
    with pytest.raises(SwgohComlinkValueError, match="is not a valid URL") as info:
        SwgohComlink(**kwargs)
    assert "s3cret" not in str(info.value)
    assert info.value.__cause__ is None


def test_async_client_rejects_the_same_urls() -> None:
    with pytest.raises(SwgohComlinkValueError) as info:
        SwgohComlinkAsync(url="localhost:3000")
    assert str(info.value) == (
        "url must be an http or https URL with a host, such as 'http://localhost:3000'; got 'localhost:3000'. "
        "If the scheme is missing, pass 'http://localhost:3000'."
    )
