"""The in-repo HTTP mock (tests/http_mock.py) fails where it should, so a green suite means something."""

from __future__ import annotations

import gzip
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

from swgoh_comlink._http import httpx
from tests.http_mock import HTTPMock, IteratorStream

URL = "http://comlink.test:3000"


def test_unrequested_response_fails_verification() -> None:
    mock = HTTPMock()
    mock.add_response(url=f"{URL}/enums")
    with pytest.raises(AssertionError, match="never requested"):
        mock._verify()


def test_optional_and_marker_relaxed_responses_pass_verification() -> None:
    mock = HTTPMock()
    mock.add_response(url=f"{URL}/enums", is_optional=True)
    mock._verify()
    relaxed = HTTPMock(assert_all_responses_were_requested=False)
    relaxed.add_response(url=f"{URL}/enums")
    relaxed._verify()


def test_unmatched_request_raises_and_fails_verification(http_mock: HTTPMock) -> None:
    http_mock.add_response(url=f"{URL}/enums")
    with httpx.Client() as client:
        client.get(f"{URL}/enums")
        with pytest.raises(httpx.TimeoutException, match="No mocked response for GET"):
            client.get(f"{URL}/metadata")
    with pytest.raises(AssertionError, match="no mocked response"):
        http_mock._verify()
    http_mock._unmatched.clear()  # let the fixture's own teardown pass


def test_a_response_is_used_once_unless_reusable(http_mock: HTTPMock) -> None:
    http_mock.add_response(json=1)
    http_mock.add_response(json=2, is_reusable=True)
    with httpx.Client() as client:
        assert [client.get(URL).json() for _ in range(4)] == [1, 2, 2, 2]


def test_a_used_non_reusable_response_is_not_sent_again(http_mock: HTTPMock) -> None:
    http_mock.add_response(json=1)
    with httpx.Client() as client:
        client.get(URL)
        with pytest.raises(httpx.TimeoutException):
            client.get(URL)
    http_mock._unmatched.clear()


def test_url_matching_ignores_query_order_but_not_values(http_mock: HTTPMock) -> None:
    http_mock.add_response(url=f"{URL}/x?a=1&b=2", json="ok")
    http_mock.add_response(url=re.compile(r".*/y$"), json="re")
    with httpx.Client() as client:
        assert client.get(f"{URL}/x?b=2&a=1").json() == "ok"
        assert client.get(f"{URL}/y").json() == "re"
    assert len(http_mock.get_requests(url=f"{URL}/x?a=1&b=2")) == 1
    assert http_mock.get_requests(url=f"{URL}/x?a=1&b=3") == []


def test_method_matching(http_mock: HTTPMock) -> None:
    http_mock.add_response(method="POST", json="posted")
    with httpx.Client() as client:
        assert client.post(URL, content=b"{}").json() == "posted"
    assert http_mock.get_request(method="post") is not None
    assert http_mock.get_request(method="GET") is None


def test_get_request_rejects_several_matches(http_mock: HTTPMock) -> None:
    http_mock.add_response(is_reusable=True)
    with httpx.Client() as client:
        client.get(URL)
        client.get(URL)
    with pytest.raises(AssertionError, match="2 requests matched"):
        http_mock.get_request()


def test_request_body_is_recorded(http_mock: HTTPMock) -> None:
    http_mock.add_response()
    with httpx.Client() as client:
        client.post(URL, content=b'{"a": 1}', headers={"X-Test": "yes"})
    request = http_mock.get_request()
    assert request is not None
    assert request.content == b'{"a": 1}'
    assert request.headers["x-test"] == "yes"


@pytest.mark.parametrize("as_stream", [False, True], ids=["content", "stream"])
def test_gzip_bodies_are_decoded_by_the_client(http_mock: HTTPMock, as_stream: bool) -> None:
    body = gzip.compress(b'{"ok": true}')
    if as_stream:
        http_mock.add_response(headers={"Content-Encoding": "gzip"}, stream=IteratorStream([body[:5], body[5:]]))
    else:
        http_mock.add_response(headers={"Content-Encoding": "gzip"}, content=body)
    with httpx.Client() as client, client.stream("GET", URL) as response:
        assert b"".join(response.iter_bytes()) == b'{"ok": true}'


def test_streamed_chunks_reach_the_client_as_sent(http_mock: HTTPMock) -> None:
    http_mock.add_response(stream=IteratorStream([b"ab", b"cd"]))
    with httpx.Client() as client, client.stream("GET", URL) as response:
        assert list(response.iter_raw()) == [b"ab", b"cd"]


async def test_async_client_and_coroutine_callback(http_mock: HTTPMock) -> None:
    async def respond(request: httpx.Request) -> httpx.Response:
        return httpx.Response(201, json={"path": request.url.path})

    http_mock.add_callback(respond, url=f"{URL}/cb")
    http_mock.add_response(url=f"{URL}/plain", stream=IteratorStream([b"1", b"2"]))
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{URL}/cb")
        assert (response.status_code, response.json()) == (201, {"path": "/cb"})
        assert (await client.get(f"{URL}/plain")).content == b"12"


def test_exception_gets_the_request_attached(http_mock: HTTPMock) -> None:
    http_mock.add_exception(httpx.ConnectError("refused"))
    with httpx.Client() as client, pytest.raises(httpx.ConnectError) as info:
        client.get(f"{URL}/enums")
    assert info.value.request.url == f"{URL}/enums"


def test_json_is_copied_when_registered(http_mock: HTTPMock) -> None:
    payload = {"a": 1}
    http_mock.add_response(json=payload)
    payload["a"] = 2
    with httpx.Client() as client:
        assert client.get(URL).json() == {"a": 1}


def test_unknown_matcher_is_rejected(http_mock: HTTPMock) -> None:
    with pytest.raises(TypeError):
        http_mock.add_response(match_json={"a": 1})


@pytest.mark.http_mock(assert_all_responses_were_requested=False)
def test_marker_relaxes_the_fixture(http_mock: HTTPMock) -> None:
    http_mock.add_response(url=f"{URL}/never")


def test_concurrent_requests_each_claim_a_different_response(http_mock: HTTPMock) -> None:
    """Without the lock, two threads can claim the same one-shot response; this catches it in about half of runs."""
    for n in range(32):
        http_mock.add_response(json=n)
    interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)  # switch threads as often as possible, so an unguarded race shows up
    try:
        with httpx.Client() as client, ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda _: client.get(URL).json(), range(32)))
    finally:
        sys.setswitchinterval(interval)
    assert sorted(results) == list(range(32))
