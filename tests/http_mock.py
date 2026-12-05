"""In-repo HTTP mock behind the ``http_mock`` fixture (defined in ``tests/conftest.py``).

The fixture patches ``HTTPTransport.handle_request`` and ``AsyncHTTPTransport.handle_async_request`` on the HTTP
package the clients use (``swgoh_comlink._http``). So everything above the transport still runs for real: base
URLs, headers, redirects, content decoding and streaming. It supports only what the suite needs. An unknown
matcher raises ``TypeError`` rather than quietly matching every request.

Rules:

* A response is sent once, unless it was registered with ``is_reusable=True``. When several responses match a
  request, the first unused one is sent. When all of them are used, the last one is sent again only if it is
  reusable.
* A request that matches no response raises ``httpx.TimeoutException``, which the clients wrap like any transport
  error, and the test fails at teardown.
* At teardown, every response must have been requested. To relax this, register it with ``is_optional=True`` or
  mark the test with ``@pytest.mark.http_mock(assert_all_responses_were_requested=False)``.
"""

from __future__ import annotations

import copy
import inspect
import re
import threading
from collections.abc import AsyncIterator, Awaitable, Callable, Iterable, Iterator
from dataclasses import dataclass, field
from typing import Any

from swgoh_comlink._http import httpx

Callback = Callable[[httpx.Request], "httpx.Response | Awaitable[httpx.Response] | None"]
UrlMatcher = str | re.Pattern[str] | httpx.URL


class IteratorStream(httpx.SyncByteStream, httpx.AsyncByteStream):
    """A response body sent chunk by chunk, to sync and async clients alike."""

    def __init__(self, chunks: Iterable[bytes]) -> None:
        self._chunks = chunks

    def __iter__(self) -> Iterator[bytes]:
        yield from self._chunks

    async def __aiter__(self) -> AsyncIterator[bytes]:
        for chunk in self._chunks:
            yield chunk


def _params(url: httpx.URL) -> dict[str, list[str]]:
    return {key: url.params.get_list(key) for key in url.params}


@dataclass
class _Matcher:
    """Which requests a registered response answers, and how many it has answered so far."""

    url: UrlMatcher | None = None
    method: str | None = None
    is_optional: bool = False
    is_reusable: bool = False
    calls: int = field(default=0, init=False)

    def match(self, request: httpx.Request) -> bool:
        if self.method is not None and request.method != self.method.upper():
            return False
        if self.url is None:
            return True
        if isinstance(self.url, re.Pattern):
            return self.url.match(str(request.url)) is not None
        expected = httpx.URL(self.url)
        # The order of query parameters does not matter. Everything else must be equal.
        return _params(expected) == _params(request.url) and expected.copy_with(query=None) == request.url.copy_with(
            query=None
        )

    def __str__(self) -> str:
        return f"{self.method or 'any method'} {self.url or 'any URL'}"


def _replayable(response: httpx.Response) -> httpx.Response:
    """*response* with a body the client still has to read, so decoding and streaming work as on the wire.

    A response built from ``content``, ``json`` or ``text`` is read, and decoded, when it is constructed. So it is
    rebuilt around its raw bytes. A response built around a stream is returned unchanged.
    """
    if not response.is_stream_consumed or not isinstance(response.stream, httpx.SyncByteStream):
        return response
    raw = b"".join(response.stream)  # a read ByteStream yields its raw bytes again
    return httpx.Response(
        response.status_code, headers=response.headers, stream=IteratorStream([raw]), extensions=response.extensions
    )


@dataclass
class HTTPMock:
    """What the ``http_mock`` fixture yields: register responses, then inspect the requests the clients sent."""

    assert_all_responses_were_requested: bool = True
    _callbacks: list[tuple[_Matcher, Callback]] = field(default_factory=list)
    _requests: list[httpx.Request] = field(default_factory=list)
    _unmatched: list[httpx.Request] = field(default_factory=list)
    _lock: threading.Lock = field(default_factory=threading.Lock)

    # ── registering ──────────────────────────────────────────────────────

    def add_response(
        self,
        status_code: int = 200,
        *,
        headers: Any = None,
        content: bytes | None = None,
        text: str | None = None,
        json: Any = None,
        stream: IteratorStream | None = None,
        **matchers: Any,
    ) -> None:
        """Answer a matching request with this response.

        Matchers: ``url`` (``str``, ``httpx.URL`` or compiled regex), ``method``, ``is_reusable`` and ``is_optional``.
        """
        json = copy.deepcopy(json)

        def respond(request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                status_code,
                headers=headers,
                content=content,
                text=text,
                json=json,
                stream=stream,
                extensions={"http_version": b"HTTP/1.1"},
            )

        self.add_callback(respond, **matchers)

    def add_callback(self, callback: Callback, **matchers: Any) -> None:
        """Answer a matching request with ``callback(request)``. The callback can be a coroutine function."""
        matchers.setdefault("is_optional", not self.assert_all_responses_were_requested)
        self._callbacks.append((_Matcher(**matchers), callback))

    def add_exception(self, exception: BaseException, **matchers: Any) -> None:
        """Raise *exception* for a matching request. A ``RequestError`` gets the request attached."""

        def fail(request: httpx.Request) -> None:
            if isinstance(exception, httpx.RequestError):
                exception.request = request
            raise exception

        self.add_callback(fail, **matchers)

    # ── inspecting ───────────────────────────────────────────────────────

    def get_requests(self, *, url: UrlMatcher | None = None, method: str | None = None) -> list[httpx.Request]:
        """Every matching request sent so far, in the order it was sent."""
        matcher = _Matcher(url=url, method=method)
        return [request for request in self._requests if matcher.match(request)]

    def get_request(self, *, url: UrlMatcher | None = None, method: str | None = None) -> httpx.Request | None:
        """The one matching request, or ``None``. More than one match is an error."""
        requests = self.get_requests(url=url, method=method)
        assert len(requests) <= 1, f"{len(requests)} requests matched; use get_requests() or narrow the filter."
        return requests[0] if requests else None

    # ── transport side ───────────────────────────────────────────────────

    def _pick(self, request: httpx.Request) -> Callback:
        with self._lock:  # clients can be driven from several threads at once
            self._requests.append(request)
            matching = [(matcher, callback) for matcher, callback in self._callbacks if matcher.match(request)]
            chosen = next(((matcher, callback) for matcher, callback in matching if not matcher.calls), None)
            if chosen is None and matching and matching[-1][0].is_reusable:
                chosen = matching[-1]
            if chosen is None:
                self._unmatched.append(request)
                registered = "\n".join(f"- {m} (used {m.calls}x)" for m, _ in self._callbacks) or "- nothing"
                raise httpx.TimeoutException(
                    f"No mocked response for {request.method} {request.url}; registered:\n{registered}",
                    request=request,
                )
            chosen[0].calls += 1
            return chosen[1]

    def _handle(self, request: httpx.Request) -> httpx.Response:
        request.read()
        response = self._pick(request)(request)
        assert isinstance(response, httpx.Response), "a sync client's callback must return a Response"
        return _replayable(response)

    async def _handle_async(self, request: httpx.Request) -> httpx.Response:
        await request.aread()
        response = self._pick(request)(request)
        if inspect.isawaitable(response):
            response = await response
        assert isinstance(response, httpx.Response), "the callback must return a Response"
        return _replayable(response)

    def _verify(self) -> None:
        """Fail the test if a required response was never requested, or a request matched no response."""
        unused = [str(m) for m, _ in self._callbacks if not m.calls and not m.is_optional]
        assert not unused, "Mocked responses never requested:\n" + "\n".join(f"- {u}" for u in unused)
        unexpected = [f"{r.method} {r.url}" for r in self._unmatched]
        assert not unexpected, "Requests with no mocked response:\n" + "\n".join(f"- {u}" for u in unexpected)
