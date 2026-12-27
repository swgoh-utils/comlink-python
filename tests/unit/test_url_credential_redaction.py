"""Credentials written into a URL (``user:password@host``) never appear in an error message or a log record.

The messages are built by the shared base class before either client does anything of its own, so these run on
the sync client.
"""

from __future__ import annotations

import logging
from typing import Any

import pytest

from swgoh_comlink import SwgohComlink
from swgoh_comlink.exceptions import SwgohComlinkValueError
from tests.unit.support import kwargs_id


@pytest.mark.parametrize(
    "kwargs",
    [
        {"url": "user:s3cret@h:3000"},
        {"url": "user:s3cret@h:3000", "port": 4000},
        {"url": "ftp://user:s3cret@h"},
        {"url": "http://user:s3cret@h:abc"},
        {"stats_url": "http://user:s3cret@stats:abc"},
        {"url": "  user@h"},
        # A password holding an unencoded "/", "?" or "#" does not parse as credentials.
        {"url": "http://user:s3/cret@h:3000"},
        {"url": "http://user:s3?cret@h:3000"},
        {"url": "http://user:s3#cret@h:3000"},
        {"stats_url": "http://user:s3/cret@stats:3223"},
        {"url": "user:s3/cret@h:3000"},
        {"url": "ftp://user:s3/cret@h"},
        {"host": "http://user:s3cret@h\x00"},
        # On https the default port is filled in first, and the standard library rejects these itself.
        {"url": "https://user:s3/cret@h"},
        {"url": "https://user:s3?cret@h"},
        {"url": "https://user:s3#cret@h"},
        {"url": "https://user:s3//cret@h"},
        {"stats_url": "https://user:s3/cret@stats"},
    ],
    ids=kwargs_id,
)
def test_url_errors_never_show_credentials(kwargs: dict[str, Any]) -> None:
    with pytest.raises(SwgohComlinkValueError) as info:
        SwgohComlink(**kwargs)
    chain = [info.value, info.value.__cause__, info.value.__context__ if not info.value.__suppress_context__ else None]
    for exc in filter(None, chain):
        for text in (str(exc), repr(exc), repr(exc.args)):
            assert "s3cret" not in text
            assert "cret" not in text
            assert "s3" not in text
            assert "user" not in text


def test_url_error_keeps_the_rest_of_the_value() -> None:
    with pytest.raises(SwgohComlinkValueError) as info:
        SwgohComlink(url="user:s3cret@h:3000")
    assert str(info.value).endswith("got 'h:3000'. If the scheme is missing, pass 'http://h:3000'.")


def test_invalid_url_error_keeps_the_library_detail_when_no_credentials_are_at_risk() -> None:
    with pytest.raises(SwgohComlinkValueError) as info:
        SwgohComlink(url="http://user:s3cret@h:abc")
    assert str(info.value) == "url 'http://h:abc' is not a valid URL: Invalid port: 'abc'"
    assert info.value.__cause__ is not None


def test_invalid_url_error_drops_the_library_detail_when_it_could_quote_a_password() -> None:
    with pytest.raises(SwgohComlinkValueError) as info:
        SwgohComlink(url="http://user:s3/cret@h:3000")
    assert str(info.value) == "url 'http://h:3000' is not a valid URL"
    assert info.value.__cause__ is None


@pytest.mark.parametrize("value", ["localhost/path@x", "h:3000/a@b", "localhost?x=a@b"])
def test_url_error_gives_no_suggestion_when_the_shown_value_may_be_cut_short(value: str) -> None:
    # Everything up to the last "@" is hidden, so what is left may not be the host: suggest nothing.
    with pytest.raises(SwgohComlinkValueError) as info:
        SwgohComlink(url=value)
    assert "If the scheme is missing" not in str(info.value)


def test_plain_http_warning_does_not_log_credentials(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING, logger="swgoh_comlink._base"):
        client = SwgohComlink(
            url="http://user:s3cret@service.test:3000",
            stats_url="http://other:pa55word@service.test:3223",
            access_key="public",
            secret_key="private",
        )
    client.close()
    (record,) = [r for r in caplog.records if "plain HTTP" in r.getMessage()]
    message = record.getMessage()
    assert "http://service.test:3000 and http://service.test:3223" in message
    for secret in ("s3cret", "pa55word", "user", "other"):
        assert secret not in message
    # The client still sends the credentials it was given.
    assert client.url_base == "http://user:s3cret@service.test:3000"
