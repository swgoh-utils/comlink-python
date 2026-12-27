# coding=utf-8
"""
Asynchronous Python 3 interface for swgoh-comlink.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
import warnings
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, Literal, TypeVar, cast, overload

from . import retry as _retry
from ._base import (
    DEFAULT_VERSION_CACHE_TTL,
    CachedEnums,
    SwgohComlinkBase,
    _bounded_error_response,
    _CachedVersions,
    _declared_length,
    _deprecated_method_alias,
    _lookup_name,
    _PreparedRequest,
    _stacklevel_outside_package,
    param_alias,
)
from ._http import httpx
from ._typed import body_decoder
from .exceptions import (
    SwgohComlinkConnectionError,
    SwgohComlinkDeprecationWarning,
    SwgohComlinkException,
    SwgohComlinkHTTPError,
    SwgohComlinkValueError,
)
from .helpers import Constants, DataItems
from .retry import RetryPolicy

if TYPE_CHECKING:
    from . import wire

__all__ = ["SwgohComlinkAsync"]

logger = logging.getLogger(__name__)

# The type a caller passes as ``decode_as=``, and so the type the call returns.
_T = TypeVar("_T")


class SwgohComlinkAsync(SwgohComlinkBase):
    """Asynchronous interface for the swgoh-comlink service.

    Instances of this class are used to query the Star Wars Galaxy of Heroes
    game servers for exposed endpoints via the swgoh-comlink proxy library
    running on the same host.

    Args:
        url (str): The URL where swgoh-comlink is running. Defaults to 'http://localhost:3000'
        access_key (str): The HMAC public key. Default to None which indicates HMAC is not used.
        secret_key (str): The HMAC private key. Default to None which indicates HMAC is not used.
        stats_url (str): The url of the swgoh-stats service (if used), such as 'http://localhost:3223'
        host (str): IP address or DNS name of server where the swgoh-comlink service is running
        port (int): TCP port number where the swgoh-comlink service is running. With 'host' it defaults to 3000;
            without 'host' it replaces the port in 'url'. [Default: None]
        stats_port (int): TCP port number of where the comlink-stats service is running. With 'host' it defaults
            to 3223; without 'host' it replaces the port in 'stats_url'. [Default: None]
        verify_ssl (bool): Whether to verify TLS certificates. [Default: True]
        version_cache_ttl (float): Seconds to cache the game/localization versions fetched from
            /metadata. 0 disables caching; ``math.inf`` caches for the client lifetime. [Default: 3600]
        retry (RetryPolicy | None): Keyword-only. Retry rate refusals and HTTP 503 responses, and optionally
            space calls to the same endpoint, as described by a
            :class:`~swgoh_comlink.retry.RetryPolicy`. [Default: None, one attempt per call and no waiting]
        max_response_bytes (int | None): Keyword-only. Largest response body, in decoded bytes, accepted from any
            endpoint except /data. A larger response raises ``SwgohComlinkValueError``; an HTTP error body is cut
            to this size. [Default: None, no limit]
        max_game_data_bytes (int | None): Keyword-only. The same limit for /data (``get_game_data``), whose
            responses are far larger than any other endpoint's. [Default: None, no limit]
        limits (httpx2.Limits | None): Keyword-only. Connection pool limits for both underlying httpx2 clients,
            such as ``httpx2.Limits(max_connections=100, max_keepalive_connections=20, keepalive_expiry=30)``.
            Give all three fields: one left out means no limit, not the default. Timeouts are not affected.
            A legacy ``httpx.Limits`` is converted with a ``SwgohComlinkDeprecationWarning`` until v3.
            [Default: None, the httpx2 defaults: 100 connections, 20 kept alive, idle ones closed after 5 s]
        timeout (float | httpx2.Timeout | None): Keyword-only. Timeout, in seconds, for requests to every
            endpoint except /data, including the stats service. A single number bounds each phase on its own:
            connecting, waiting for a free pooled connection, sending and each read, so an unreachable host
            takes up to that long to fail. Pass an ``httpx2.Timeout`` to set the phases apart, such as
            ``httpx2.Timeout(120, connect=5)``; a ``Timeout`` is passed through as given, unchecked, and
            ``httpx2.Timeout(None)`` disables timeouts. A timeout raises ``SwgohComlinkTimeoutError``.
            [Default: None, 120 seconds for every phase]
        game_data_timeout (float | httpx2.Timeout | None): Keyword-only. The same for /data
            (``get_game_data``), whose responses take far longer than any other endpoint's.
            [Default: None, 300 seconds for every phase]

    Raises:
        SwgohComlinkValueError: If 'url' is not an http or https URL with a host (unless 'host' is given), a
            URL cannot be parsed, or a timeout or size limit is not positive.
        SwgohComlinkTypeError: If 'retry', 'limits', a timeout or a size limit has the wrong type.

    Notes:
        If the 'host' parameter is provided, the 'url' and 'stats_url' parameters are ignored. An IPv6 address
        can be passed as 'host' with or without brackets.

        A network failure raises ``SwgohComlinkTransportError``; its subclasses ``SwgohComlinkConnectionError``
        (the request was never sent) and ``SwgohComlinkTimeoutError`` identify failures to connect and timeouts.

    Examples:
        Basic usage::

            comlink = SwgohComlinkAsync()
            player = await comlink.get_player(allycode=123456789)

        As a context manager::

            async with SwgohComlinkAsync() as comlink:
                player = await comlink.get_player(allycode=123456789)
    """

    __comlink_type__ = "SwgohComlinkAsync"
    _log = logger

    def __init__(
        self,
        url: str = "http://localhost:3000",
        stats_url: str = "http://localhost:3223",
        access_key: str | None = None,
        secret_key: str | None = None,
        host: str | None = None,
        port: int | None = None,
        stats_port: int | None = None,
        verify_ssl: bool = True,
        version_cache_ttl: float = DEFAULT_VERSION_CACHE_TTL,
        *,
        retry: RetryPolicy | None = None,
        max_response_bytes: int | None = None,
        max_game_data_bytes: int | None = None,
        limits: httpx.Limits | None = None,
        timeout: float | httpx.Timeout | None = None,
        game_data_timeout: float | httpx.Timeout | None = None,
    ) -> None:
        super().__init__(
            url=url,
            stats_url=stats_url,
            access_key=access_key,
            secret_key=secret_key,
            host=host,
            port=port,
            stats_port=stats_port,
            verify_ssl=verify_ssl,
            version_cache_ttl=version_cache_ttl,
            retry=retry,
            max_response_bytes=max_response_bytes,
            max_game_data_bytes=max_game_data_bytes,
            limits=limits,
            timeout=timeout,
            game_data_timeout=game_data_timeout,
        )
        self._version_lock = asyncio.Lock()
        self._enums_lock = asyncio.Lock()
        self.client = httpx.AsyncClient(
            base_url=self.url_base,
            headers={"Content-Type": "application/json"},
            verify=self.verify_ssl,
            timeout=self._client_timeout,
            **self._pool_limits,
        )
        self.stats_client = httpx.AsyncClient(
            base_url=self.stats_url_base,
            headers={"Content-Type": "application/json"},
            verify=self.verify_ssl,
            timeout=self._client_timeout,
            **self._pool_limits,
        )

    async def __aenter__(self) -> SwgohComlinkAsync:
        return self

    async def __aexit__(self, exc_type: type[BaseException] | None, exc_val: BaseException | None, exc_tb: Any) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        """Close the underlying HTTP client connections.

        The stats client is closed even when closing the main client fails; that first failure is raised.
        """
        try:
            await self.client.aclose()
        except BaseException:
            # The first failure is the one to report; a second one would only hide it.
            with contextlib.suppress(Exception):
                await self.stats_client.aclose()
            raise
        await self.stats_client.aclose()

    async def _request(
        self,
        method: str = "POST",
        endpoint: str = "",
        payload: dict[str, Any] | list[Any] | None = None,
        stats: bool = False,
        timeout: float | httpx.Timeout | None = None,
        *,
        decode: Callable[[bytes], Any] | None = None,
    ) -> Any:
        """Send an HTTP request to the comlink service: the single gateway for all HTTP communication.

        The body is decoded as a JSON object or array, or by *decode* when one is given.

        Each attempt waits for admission (pacing and rate holds), is sent, and on an HTTP error or a failure to
        connect asks the shared retry core in ``_base`` whether to try again, so both clients retry identically.

        Raises:
            SwgohComlinkHTTPError: When the service answers with an HTTP error status, after any retries
                allowed by the client's retry policy. Subclasses identify rate refusals, HTTP 503 and 4xx.
            SwgohComlinkTransportError: On a network failure. ``SwgohComlinkConnectionError`` (retried when the
                policy sets ``retry_connect_errors``) and ``SwgohComlinkTimeoutError`` identify its kind.
            SwgohComlinkDecodeError: When the response is not a JSON object or array, or *decode* rejects it.
        """
        attempt, extra = 1, 0.0
        while True:
            await self._admit(endpoint, stats, extra)
            try:
                return await self._send(method, endpoint, payload, stats, timeout, decode=decode)
            except (SwgohComlinkHTTPError, SwgohComlinkConnectionError) as exc:
                extra = self._retry_wait(exc, attempt, endpoint, stats)
                if extra is None:
                    raise
                attempt += 1

    async def _admit(self, endpoint: str, stats: bool, extra: float) -> None:
        """Sleep until *endpoint* admits the next attempt.

        Any exception raised while sleeping (a ``KeyboardInterrupt`` or, in the async client, a cancelled task)
        gives the reserved slot back before it propagates, so an interrupted caller never leaves a gap that
        later callers wait out.
        """
        admission = self._admission(endpoint, stats, extra)
        while (wait := admission.next_wait()) is not None:
            try:
                await _retry._async_sleep(wait)
            except BaseException:
                admission.abandon()
                raise

    async def _send(
        self,
        method: str,
        endpoint: str,
        payload: dict[str, Any] | list[Any] | None,
        stats: bool,
        timeout: float | httpx.Timeout | None,
        *,
        decode: Callable[[bytes], Any] | None = None,
    ) -> Any:
        """Make one attempt at a request. Headers, including the HMAC signature, are rebuilt per attempt."""
        request = self._prepare_request(method, endpoint, payload, stats, timeout)
        client = self.stats_client if request.stats else self.client
        try:
            if request.limit is None:
                response = await client.request(request.method, request.url, **request.kwargs)
                content = response.content
            else:
                response, content = await self._receive_limited(client, request, endpoint, request.limit)
        except httpx.RequestError as e:
            raise self._transport_error(e, request.method, endpoint, request.stats) from e
        return self._interpret_response(response, content, decode)

    async def _receive_limited(
        self, client: httpx.AsyncClient, request: _PreparedRequest, endpoint: str, limit: int
    ) -> tuple[httpx.Response, bytes]:
        """Stream one response, reading at most *limit* decoded bytes of its body; return it and the body.

        A success larger than *limit* raises ``SwgohComlinkValueError``, before any of the body is read when
        ``Content-Length`` already exceeds it. An error response comes back as a copy whose body is cut to
        *limit* bytes.
        """
        async with client.stream(request.method, request.url, **request.kwargs) as r:
            if r.is_success and (declared := _declared_length(r.headers)) is not None and declared > limit:
                raise self._too_large(endpoint, request.limit_name, limit, declared)
            chunks: list[bytes] = []
            size = 0
            async for chunk in r.aiter_bytes():
                chunks.append(chunk)
                size += len(chunk)
                if size > limit:
                    if r.is_success:
                        raise self._too_large(endpoint, request.limit_name, limit)
                    break
            body = b"".join(chunks)
            if not r.is_success:
                error = _bounded_error_response(r, body[:limit])
                return error, error.content
            return r, body

    async def _post(
        self,
        endpoint: str = "",
        payload: dict[str, Any] | list[Any] | None = None,
        stats: bool = False,
        timeout: float | httpx.Timeout | None = None,
        *,
        decode: Callable[[bytes], Any] | None = None,
    ) -> Any:
        """Send a POST request to the comlink service.

        Convenience wrapper around :meth:`_request`.
        """
        return await self._request(
            method="POST", endpoint=endpoint, payload=payload, stats=stats, timeout=timeout, decode=decode
        )

    async def _get_versions(self, refresh: bool = False) -> _CachedVersions:
        """Return the current game/localization versions, served from the instance cache.

        Args:
            refresh: When True, bypass the cache and fetch fresh values from /metadata.
        """
        if not refresh:
            cached = self._cached_versions()
            if cached is not None:
                return cached
        async with self._version_lock:
            # Double-check inside the lock so concurrent cold-cache callers
            # coalesce into a single /metadata request.
            if not refresh:
                cached = self._cached_versions()
                if cached is not None:
                    return cached
            metadata = await self.get_game_metadata()
            return self._store_versions(*self._versions_from_metadata(metadata))

    async def _get_game_version(self) -> str:
        return (await self._get_versions()).require_game()

    # ── Public API methods ───────────────────────────────────────────────

    @overload
    async def get_unit_stats(
        self,
        request_payload: dict[str, Any] | list[Any],
        flags: list[str] | None = None,
        language: str | None = None,
        *,
        decode_as: None = None,
    ) -> list[Any] | dict[str, Any]: ...

    @overload
    async def get_unit_stats(
        self,
        request_payload: dict[str, Any] | list[Any],
        flags: list[str] | None = None,
        language: str | None = None,
        *,
        decode_as: type[_T],
    ) -> _T: ...

    async def get_unit_stats(
        self,
        request_payload: dict[str, Any] | list[Any],
        flags: list[str] | None = None,
        language: str | None = None,
        *,
        decode_as: type[Any] | None = None,
    ) -> Any:
        """
        Calculate unit stats using the swgoh-stats service interface to swgoh-comlink.

        Args:
            request_payload: Dictionary or list of dictionaries containing units for which to calculate stats.
            flags: List of strings specifying which flags to include in the request URI.
            language: String indicating the desired localized language. Default "eng_us".
            decode_as: Keyword-only. A type to decode the response into in place of a list of dictionaries.
                The stats service's response has no generated model: pass a type of your own, such as
                ``list[MyUnit]``. Needs the optional ``msgspec`` extra. [Defaults to None]

        Returns:
            Input object with the calculated stats for the specified units included. With ``decode_as``, an
            instance of that type.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        decode = body_decoder(decode_as)
        endpoint_string = self._build_unit_stats_endpoint(flags, language)
        if isinstance(request_payload, dict):
            request_payload = [request_payload]
        return await self._post(endpoint=endpoint_string, payload=request_payload, stats=True, decode=decode)

    @overload
    async def get_enums(
        self,
        refresh: bool = False,
        *,
        decode_as: None = None,
    ) -> dict[str, Any]: ...

    @overload
    async def get_enums(
        self,
        refresh: bool = False,
        *,
        decode_as: type[_T],
    ) -> _T: ...

    async def get_enums(self, refresh: bool = False, *, decode_as: type[Any] | None = None) -> Any:
        """
        Get an object containing the game data enums.

        Unlike most endpoints, ``/enums`` uses a GET request.

        The response is cached on the instance as ``enums``, with the game data version it was fetched
        under as ``enums_version``; ``enums_cache`` holds both in one record, published by one assignment.
        Later calls return the cached response while the game data version is unchanged and fetch it
        again once it changes. The version is read through the instance version cache (see
        ``version_cache_ttl``), so a check usually makes no request. When the version cannot be
        determined, the enums are fetched and returned without being cached.

        Args:
            refresh: When True, fetch the game data version and the enums again even if they are cached.
            decode_as: Keyword-only. A type to decode the response into in place of a dictionary, such as
                ``dict[str, dict[str, int]]``. The enums are then fetched on every call: a decoded response
                is neither read from the cache nor stored in it. Needs the optional ``msgspec`` extra.
                [Defaults to None]

        Returns:
            A dictionary containing the game data enums. A cached response is the same object as ``enums``:
            copy it before changing it. With ``decode_as``, an instance of that type.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        if decode_as is not None:
            return await self._request(method="GET", endpoint="enums", decode=body_decoder(decode_as))
        async with self._enums_lock:
            try:
                version = (await self._get_versions(refresh=refresh)).require_game()
            except SwgohComlinkException:
                return cast(dict[str, Any], await self._request(method="GET", endpoint="enums"))
            cached = self._enums_cache
            if not refresh and cached.enums is not None and cached.version == version:
                return cached.enums
            enums = cast(dict[str, Any], await self._request(method="GET", endpoint="enums"))
            # One assignment, so a reader of enums_cache never sees this response with another version.
            self._enums_cache = CachedEnums(enums=enums, version=version)
            return enums

    # alias for non PEP usage of direct endpoint calls
    getEnums = _deprecated_method_alias(get_enums)

    @overload
    async def get_events(
        self,
        enums: Literal[False] = False,
        *,
        decode_as: None = None,
    ) -> wire.Events: ...

    @overload
    async def get_events(
        self,
        enums: bool = False,
        *,
        decode_as: None = None,
    ) -> dict[str, list[Any]]: ...

    @overload
    async def get_events(
        self,
        enums: bool = False,
        *,
        decode_as: type[_T],
    ) -> _T: ...

    async def get_events(self, enums: bool = False, *, decode_as: type[Any] | None = None) -> Any:
        """
        Get an object containing the events game data.

        Args:
            enums: Boolean flag to indicate whether enum value should be converted in response. [Default is False]
            decode_as: Keyword-only. A type to decode the response into in place of a dictionary, such as
                ``swgoh_comlink.models.Events`` or a type of your own that declares only the fields you read.
                Needs the optional ``msgspec`` extra. [Defaults to None]

        Returns:
            A single element dictionary containing a list of the events game data, described by
            ``swgoh_comlink.wire.Events`` when ``enums`` is False. With ``decode_as``, an instance of that type.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        payload = {"payload": {}, "enums": enums}
        return await self._post(endpoint="getEvents", payload=payload, decode=body_decoder(decode_as))

    # alias for non PEP usage of direct endpoint calls
    getEvents = _deprecated_method_alias(get_events)

    @overload
    async def get_game_data(
        self,
        version: str = "",
        include_pve_units: bool = True,
        request_segment: int = 0,
        enums: Literal[False] = False,
        items: str | DataItems | int | None = None,
        device_platform: str = "Android",
        *,
        strip_empty: Literal[False] = False,
        decode_as: None = None,
    ) -> wire.GameData: ...

    @overload
    async def get_game_data(
        self,
        version: str = "",
        include_pve_units: bool = True,
        request_segment: int = 0,
        enums: bool = False,
        items: str | DataItems | int | None = None,
        device_platform: str = "Android",
        *,
        strip_empty: bool = False,
        decode_as: None = None,
    ) -> dict[str, Any]: ...

    @overload
    async def get_game_data(
        self,
        version: str = "",
        include_pve_units: bool = True,
        request_segment: int = 0,
        enums: bool = False,
        items: str | DataItems | int | None = None,
        device_platform: str = "Android",
        *,
        strip_empty: bool = False,
        decode_as: type[_T],
    ) -> _T: ...

    async def get_game_data(
        self,
        version: str = "",
        include_pve_units: bool = True,
        request_segment: int = 0,
        enums: bool = False,
        items: str | DataItems | int | None = None,
        device_platform: str = "Android",
        *,
        strip_empty: bool = False,
        decode_as: type[Any] | None = None,
    ) -> Any:
        """
        Get game data.

        Args:
            version: string (found in metadata key value 'latestGamedataVersion')
            include_pve_units: boolean [Defaults to True]
            request_segment: integer >=0 [Defaults to 0]
            enums: boolean [Defaults to False]
            items: string [Defaults to None] bitwise value indicating the collections to retrieve from game.
                NOTE: this parameter is mutually exclusive with request_segment.
            device_platform: string [Defaults to "Android"]
            strip_empty: Keyword-only. Drop collections that came back empty (``[]``) or null, e.g. the ones
                not selected by ``items``. [Defaults to False, which returns every collection key]
            decode_as: Keyword-only. A type to decode the response into in place of a dictionary, such as
                ``swgoh_comlink.models.GameData`` or a type of your own that declares only the fields you read.
                Needs the optional ``msgspec`` extra. The game data is by far the
                largest response, so a type that declares only the collections and fields you read saves the
                most here. Cannot be combined with ``strip_empty``. [Defaults to None]

        Returns:
            A dictionary containing the game data, described by
            ``swgoh_comlink.wire.GameData`` when ``enums`` and ``strip_empty`` are False. With ``decode_as``, an instance of that type.

        Raises:
            SwgohComlinkValueError: When ``decode_as`` and ``strip_empty`` are both given.
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        if decode_as is not None and strip_empty:
            raise SwgohComlinkValueError(
                "strip_empty changes the dictionary response, so it cannot be combined with decode_as."
            )
        decode = body_decoder(decode_as)
        if version == "":
            game_version = await self._get_game_version()
        else:
            game_version = version

        payload = self._build_game_data_payload(
            game_version=game_version,
            include_pve_units=include_pve_units,
            request_segment=request_segment,
            enums=enums,
            items=items,
            device_platform=device_platform,
        )
        game_data = await self._post(endpoint="data", payload=payload, timeout=self._data_timeout, decode=decode)
        return self._strip_empty_collections(game_data) if strip_empty else game_data

    # alias for non PEP usage of direct endpoint calls
    getGameData = _deprecated_method_alias(get_game_data)

    @overload
    async def get_localization(
        self,
        localization_id: str | None = None,
        locale: str | None = None,
        unzip: bool = False,
        enums: bool = False,
        *,
        decode_as: None = None,
    ) -> dict[str, Any]: ...

    @overload
    async def get_localization(
        self,
        localization_id: str | None = None,
        locale: str | None = None,
        unzip: bool = False,
        enums: bool = False,
        *,
        decode_as: type[_T],
    ) -> _T: ...

    async def get_localization(
        self,
        localization_id: str | None = None,
        locale: str | None = None,
        unzip: bool = False,
        enums: bool = False,
        *,
        decode_as: type[Any] | None = None,
    ) -> Any:
        """
        Get localization data from game.

        Args:
            localization_id: latestLocalizationBundleVersion found in game metadata.
            locale: string Specify only a specific locale to retrieve [for example "ENG_US"]
            unzip: boolean [Defaults to False]
            enums: boolean [Defaults to False]
            decode_as: Keyword-only. A type to decode the response into in place of a dictionary. The response
                has no generated model, because its shape depends on ``unzip``: with ``unzip=True`` it is a map
                of file name to text, ``dict[str, str]``. Needs the optional ``msgspec`` extra.
                [Defaults to None]

        Returns:
            A dictionary containing the localization data. With ``decode_as``, an instance of that type.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        decode = body_decoder(decode_as)
        if not localization_id:
            localization_id = (await self._get_versions()).require_language()

        if locale:
            localization_id = localization_id + ":" + locale.upper()

        payload = {"unzip": unzip, "enums": enums, "payload": {"id": localization_id}}
        return await self._post(endpoint="localization", payload=payload, decode=decode)

    # aliases for non PEP usage of direct endpoint calls
    getLocalization = _deprecated_method_alias(get_localization)
    getLocalizationBundle = _deprecated_method_alias(get_localization)
    get_localization_bundle = get_localization

    @overload
    async def get_game_metadata(
        self,
        client_specs: dict[str, Any] | None = None,
        enums: Literal[False] = False,
        *,
        decode_as: None = None,
    ) -> wire.GameMetadata: ...

    @overload
    async def get_game_metadata(
        self,
        client_specs: dict[str, Any] | None = None,
        enums: bool = False,
        *,
        decode_as: None = None,
    ) -> dict[str, Any]: ...

    @overload
    async def get_game_metadata(
        self,
        client_specs: dict[str, Any] | None = None,
        enums: bool = False,
        *,
        decode_as: type[_T],
    ) -> _T: ...

    async def get_game_metadata(
        self,
        client_specs: dict[str, Any] | None = None,
        enums: bool = False,
        *,
        decode_as: type[Any] | None = None,
    ) -> Any:
        """
        Get the game metadata. Game metadata contains the current game and localization versions.

        Args:
            client_specs: Optional dictionary containing client specifications.
            enums: Boolean signifying whether enums in response should be translated to text. [Default: False]
            decode_as: Keyword-only. A type to decode the response into in place of a dictionary, such as
                ``swgoh_comlink.models.GameMetadata`` or a type of your own that declares only the fields you read.
                Needs the optional ``msgspec`` extra. A decoded response does not refresh the
                client's cached game and localization versions. [Defaults to None]

        Returns:
            A dictionary containing the game metadata, described by
            ``swgoh_comlink.wire.GameMetadata`` when ``enums`` is False. With ``decode_as``, an instance of that type.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        decode = body_decoder(decode_as)
        if client_specs:
            payload: dict[str, Any] = {"payload": {"clientSpecs": client_specs}, "enums": enums}
        elif enums:
            payload = {"enums": True}
        else:
            payload = {}
        if decode is not None:
            return await self._post(endpoint="metadata", payload=payload, decode=decode)
        metadata = cast(dict[str, Any], await self._post(endpoint="metadata", payload=payload))
        # Opportunistically refresh the version cache; enums=True responses are
        # skipped since their values may be translated.
        if not enums and isinstance(metadata, dict):
            game, language = self._versions_from_metadata(metadata)
            if game is not None and language is not None:
                self._store_versions(game, language)
        return metadata

    # alias for non PEP usage of direct endpoint calls
    getGameMetaData = _deprecated_method_alias(get_game_metadata)
    getMetaData = _deprecated_method_alias(get_game_metadata)
    get_metadata = get_game_metadata

    @overload
    async def get_player(
        self,
        allycode: str | int | None = None,
        player_id: str | None = None,
        enums: Literal[False] = False,
        *,
        decode_as: None = None,
    ) -> wire.PlayerProfile: ...

    @overload
    async def get_player(
        self,
        allycode: str | int | None = None,
        player_id: str | None = None,
        enums: bool = False,
        *,
        decode_as: None = None,
    ) -> dict[str, Any]: ...

    @overload
    async def get_player(
        self,
        allycode: str | int | None = None,
        player_id: str | None = None,
        enums: bool = False,
        *,
        decode_as: type[_T],
    ) -> _T: ...

    async def get_player(
        self,
        allycode: str | int | None = None,
        player_id: str | None = None,
        enums: bool = False,
        *,
        decode_as: type[Any] | None = None,
    ) -> Any:
        """
        Get player information from game. Either allycode or player_id must be provided.

        Args:
            allycode: integer or string representing player allycode
            player_id: string representing player game ID
            enums: boolean [Defaults to False]
            decode_as: Keyword-only. A type to decode the response into in place of a dictionary, such as
                ``swgoh_comlink.models.PlayerProfile`` or a ``msgspec.Struct`` of your own that declares only
                the fields you read. Needs the optional ``msgspec`` extra. [Defaults to None]

        Returns:
            A dictionary containing the player information, described by ``swgoh_comlink.wire.PlayerProfile``
            when ``enums`` is False. With ``decode_as``, an instance of that type.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        payload = self._get_player_payload(allycode=allycode, player_id=player_id, enums=enums)
        return await self._post(endpoint="player", payload=payload, decode=body_decoder(decode_as))

    # alias for non PEP usage of direct endpoint calls
    getPlayer = _deprecated_method_alias(get_player)

    @overload
    async def get_player_arena(
        self,
        allycode: str | int | None = None,
        player_id: str | None = None,
        player_details_only: bool = False,
        enums: Literal[False] = False,
        *,
        decode_as: None = None,
    ) -> wire.PlayerArenaProfile: ...

    @overload
    async def get_player_arena(
        self,
        allycode: str | int | None = None,
        player_id: str | None = None,
        player_details_only: bool = False,
        enums: bool = False,
        *,
        decode_as: None = None,
    ) -> dict[str, Any]: ...

    @overload
    async def get_player_arena(
        self,
        allycode: str | int | None = None,
        player_id: str | None = None,
        player_details_only: bool = False,
        enums: bool = False,
        *,
        decode_as: type[_T],
    ) -> _T: ...

    @param_alias(param="player_details_only", alias="playerDetailsOnly")
    async def get_player_arena(
        self,
        allycode: str | int | None = None,
        player_id: str | None = None,
        player_details_only: bool = False,
        enums: bool = False,
        *,
        decode_as: type[Any] | None = None,
    ) -> Any:
        """
        Get player arena information from game. Either allycode or player_id must be provided.

        Args:
            allycode: integer or string representing player allycode
            player_id: string representing player game ID
            player_details_only: filter results to only player details [Defaults to False]
            enums: boolean [Defaults to False]
            decode_as: Keyword-only. A type to decode the response into in place of a dictionary, such as
                ``swgoh_comlink.models.PlayerArenaProfile`` or a type of your own that declares only the fields you read.
                Needs the optional ``msgspec`` extra. [Defaults to None]

        Returns:
            A dictionary containing the player arena information, described by
            ``swgoh_comlink.wire.PlayerArenaProfile`` when ``enums`` is False. With ``decode_as``, an instance of that type.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        decode = body_decoder(decode_as)
        payload = self._get_player_payload(allycode=allycode, player_id=player_id, enums=enums)
        payload["payload"]["playerDetailsOnly"] = player_details_only
        return await self._post(endpoint="playerArena", payload=payload, decode=decode)

    # alias to allow for get_arena() calls as a shortcut for get_player_arena() and non PEP variations
    get_arena = get_player_arena
    get_player_arena_profile = get_player_arena
    getPlayerArena = _deprecated_method_alias(get_player_arena)
    getPlayerArenaProfile = _deprecated_method_alias(get_player_arena)

    @overload
    async def get_guild(
        self,
        guild_id: str,
        include_recent_guild_activity_info: bool = False,
        enums: Literal[False] = False,
        *,
        decode_as: None = None,
    ) -> wire.Guild: ...

    @overload
    async def get_guild(
        self,
        guild_id: str,
        include_recent_guild_activity_info: bool = False,
        enums: bool = False,
        *,
        decode_as: None = None,
    ) -> dict[str, Any]: ...

    @overload
    async def get_guild(
        self,
        guild_id: str,
        include_recent_guild_activity_info: bool = False,
        enums: bool = False,
        *,
        decode_as: type[_T],
    ) -> _T: ...

    @param_alias(param="include_recent_guild_activity_info", alias="includeRecent")
    async def get_guild(
        self,
        guild_id: str,
        include_recent_guild_activity_info: bool = False,
        enums: bool = False,
        *,
        decode_as: type[Any] | None = None,
    ) -> Any:
        """
        Get guild information for a specific Guild ID.

        Args:
            guild_id: String ID of guild to retrieve.
            include_recent_guild_activity_info: boolean [Default: False]
            enums: Should enums in response be translated to text. [Default: False]
            decode_as: Keyword-only. A type to decode the guild into in place of a dictionary, such as
                ``swgoh_comlink.models.Guild`` or a ``msgspec.Struct`` of your own that declares only the
                fields you read. The type describes the guild itself. A type of your own that declares a
                ``guild`` key describes the whole ``{"guild": ...}`` response instead, and is decoded from
                it. Needs the optional ``msgspec`` extra. [Defaults to None]

        Returns:
            A dictionary containing the guild information, described by ``swgoh_comlink.wire.Guild`` when
            ``enums`` is False. With ``decode_as``, an instance of that type. Either way it is the guild
            itself, not the ``{"guild": ...}`` object the service wraps it in.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        if not guild_id:
            raise SwgohComlinkValueError("guild_id must not be empty.")
        payload = {
            "payload": {"guildId": guild_id, "includeRecentGuildActivityInfo": include_recent_guild_activity_info},
            "enums": enums,
        }
        if decode_as is not None:
            decode = body_decoder(decode_as, unwrap="guild")
            return await self._post(endpoint="guild", payload=payload, decode=decode)
        guild: dict[str, Any] = cast(dict[str, Any], await self._post(endpoint="guild", payload=payload))
        if "guild" in guild.keys():
            guild = guild["guild"]
        return guild

    # alias for non PEP usage of direct endpoint calls
    getGuild = _deprecated_method_alias(get_guild)

    @overload
    async def get_guilds_by_name(
        self,
        name: str,
        start_index: int = 0,
        count: int = 10,
        enums: Literal[False] = False,
        *,
        decode_as: None = None,
    ) -> wire.GuildSearchResults: ...

    @overload
    async def get_guilds_by_name(
        self,
        name: str,
        start_index: int = 0,
        count: int = 10,
        enums: bool = False,
        *,
        decode_as: None = None,
    ) -> dict[str, Any]: ...

    @overload
    async def get_guilds_by_name(
        self,
        name: str,
        start_index: int = 0,
        count: int = 10,
        enums: bool = False,
        *,
        decode_as: type[_T],
    ) -> _T: ...

    async def get_guilds_by_name(
        self,
        name: str,
        start_index: int = 0,
        count: int = 10,
        enums: bool = False,
        *,
        decode_as: type[Any] | None = None,
    ) -> Any:
        """
        Search for guild by name and return match.

        Args:
            name: string for guild name search
            start_index: integer for where in the result list to begin
            count: integer for max matches to return [Default: 10]
            enums: Whether to translate enums in response to text [Default: False]
            decode_as: Keyword-only. A type to decode the response into in place of a dictionary, such as
                ``swgoh_comlink.models.GuildSearchResults`` or a type of your own that declares only the fields you read.
                Needs the optional ``msgspec`` extra. [Defaults to None]

        Returns:
            A dictionary containing the guild search results, described by
            ``swgoh_comlink.wire.GuildSearchResults`` when ``enums`` is False. With ``decode_as``, an instance of that type.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        decode = body_decoder(decode_as)
        payload = {
            "payload": {"name": name, "filterType": 4, "startIndex": start_index, "count": count},
            "enums": enums,
        }
        return await self._post(endpoint="getGuilds", payload=payload, decode=decode)

    # alias for non PEP usage of direct endpoint calls
    getGuildByName = _deprecated_method_alias(get_guilds_by_name)

    @overload
    async def get_guilds_by_criteria(
        self,
        search_criteria: dict[str, Any],
        start_index: int = 0,
        count: int = 10,
        enums: Literal[False] = False,
        *,
        decode_as: None = None,
    ) -> wire.GuildSearchResults: ...

    @overload
    async def get_guilds_by_criteria(
        self,
        search_criteria: dict[str, Any],
        start_index: int = 0,
        count: int = 10,
        enums: bool = False,
        *,
        decode_as: None = None,
    ) -> dict[str, Any]: ...

    @overload
    async def get_guilds_by_criteria(
        self,
        search_criteria: dict[str, Any],
        start_index: int = 0,
        count: int = 10,
        enums: bool = False,
        *,
        decode_as: type[_T],
    ) -> _T: ...

    async def get_guilds_by_criteria(
        self,
        search_criteria: dict[str, Any],
        start_index: int = 0,
        count: int = 10,
        enums: bool = False,
        *,
        decode_as: type[Any] | None = None,
    ) -> Any:
        """
        Search for guild by guild criteria and return matches.

        Args:
            search_criteria: Dictionary of search criteria
            start_index: integer for where in the result list to begin
            count: integer for max matches to return
            enums: Whether to translate enum values to text [Default: False]
            decode_as: Keyword-only. A type to decode the response into in place of a dictionary, such as
                ``swgoh_comlink.models.GuildSearchResults`` or a type of your own that declares only the fields you read.
                Needs the optional ``msgspec`` extra. [Defaults to None]

        Returns:
            A dictionary containing the guild search results, described by
            ``swgoh_comlink.wire.GuildSearchResults`` when ``enums`` is False. With ``decode_as``, an instance of that type.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        decode = body_decoder(decode_as)
        payload = {
            "payload": {"searchCriteria": search_criteria, "filterType": 5, "startIndex": start_index, "count": count},
            "enums": enums,
        }
        return await self._post(endpoint="getGuilds", payload=payload, decode=decode)

    # alias for non PEP usage of direct endpoint calls
    getGuildByCriteria = _deprecated_method_alias(get_guilds_by_criteria)

    @overload
    async def get_leaderboard(
        self,
        leaderboard_type: int,
        *,
        league: int | str | None = None,
        division: int | str | None = None,
        event_instance_id: str | None = None,
        group_id: str | None = None,
        enums: Literal[False] = False,
        decode_as: None = None,
    ) -> wire.LeaderboardResponse: ...

    @overload
    async def get_leaderboard(
        self,
        leaderboard_type: int,
        *,
        league: int | str | None = None,
        division: int | str | None = None,
        event_instance_id: str | None = None,
        group_id: str | None = None,
        enums: bool = False,
        decode_as: None = None,
    ) -> dict[str, Any]: ...

    @overload
    async def get_leaderboard(
        self,
        leaderboard_type: int,
        *,
        league: int | str | None = None,
        division: int | str | None = None,
        event_instance_id: str | None = None,
        group_id: str | None = None,
        enums: bool = False,
        decode_as: type[_T],
    ) -> _T: ...

    async def get_leaderboard(
        self,
        leaderboard_type: int,
        *,
        league: int | str | None = None,
        division: int | str | None = None,
        event_instance_id: str | None = None,
        group_id: str | None = None,
        enums: bool = False,
        decode_as: type[Any] | None = None,
    ) -> Any:
        """
        Retrieve Grand Arena Championship leaderboard information.

        Args:
            leaderboard_type: Type 4 for GAC brackets, Type 6 for global leaderboards.
            league: Enum value or string name for league.
            division: Enum value or string name for division.
            event_instance_id: Event+instance ID (for type 4).
            group_id: Group ID (for type 4).
            enums: Whether to translate enum values to text [Default: False]
            decode_as: Keyword-only. A type to decode the response into in place of a dictionary, such as
                ``swgoh_comlink.models.LeaderboardResponse`` or a type of your own that declares only the fields you read.
                Needs the optional ``msgspec`` extra. [Defaults to None]

        Returns:
            A dictionary containing the leaderboard data, described by
            ``swgoh_comlink.wire.LeaderboardResponse`` when ``enums`` is False. With ``decode_as``, an instance of that type.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        decode = body_decoder(decode_as)
        leagues = Constants.LEAGUES
        divisions = Constants.DIVISIONS
        if isinstance(league, str):
            league = _lookup_name("league", leagues, league)
        if isinstance(division, int) and len(str(division)) == 1:
            division = _lookup_name("division", divisions, str(division))
        if isinstance(division, str):
            division = _lookup_name("division", divisions, division)
        inner_payload: dict[str, Any] = {"leaderboardType": leaderboard_type}
        payload: dict[str, Any] = {"payload": inner_payload, "enums": enums}
        if leaderboard_type == 4:
            inner_payload["eventInstanceId"] = event_instance_id
            inner_payload["groupId"] = group_id
        elif leaderboard_type == 6:
            inner_payload["league"] = league
            inner_payload["division"] = division
        return await self._post(endpoint="getLeaderboard", payload=payload, decode=decode)

    # alias for non PEP usage of direct endpoint calls
    getLeaderboard = _deprecated_method_alias(get_leaderboard)
    get_gac_leaderboard = get_leaderboard
    getGacLeaderboard = _deprecated_method_alias(get_leaderboard)

    @overload
    async def get_guild_leaderboard(
        self,
        leaderboard_id: list[dict[str, Any]],
        count: int = 200,
        enums: Literal[False] = False,
        *,
        decode_as: None = None,
    ) -> wire.GuildLeaderboardResponse: ...

    @overload
    async def get_guild_leaderboard(
        self,
        leaderboard_id: list[dict[str, Any]],
        count: int = 200,
        enums: bool = False,
        *,
        decode_as: None = None,
    ) -> dict[str, Any]: ...

    @overload
    async def get_guild_leaderboard(
        self,
        leaderboard_id: list[dict[str, Any]],
        count: int = 200,
        enums: bool = False,
        *,
        decode_as: type[_T],
    ) -> _T: ...

    async def get_guild_leaderboard(
        self,
        leaderboard_id: list[dict[str, Any]],
        count: int = 200,
        enums: bool = False,
        *,
        decode_as: type[Any] | None = None,
    ) -> Any:
        """
        Fetches the guild leaderboard data for given leaderboard ID.

        Parameters:
            leaderboard_id: A list containing one leaderboard ID dictionary.
            count: The number of leaderboard entries to retrieve. [Default: 200]
            enums: Whether or not to translate enum values. [Default: False]
            decode_as: Keyword-only. A type to decode the response into in place of a dictionary, such as
                ``swgoh_comlink.models.GuildLeaderboardResponse`` or a type of your own that declares only the fields you read.
                Needs the optional ``msgspec`` extra. [Defaults to None]

        Returns:
            A dictionary containing the guild leaderboard data, described by
            ``swgoh_comlink.wire.GuildLeaderboardResponse`` when ``enums`` is False. With ``decode_as``, an instance of that type.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        decode = body_decoder(decode_as)
        payload = dict(payload={"leaderboardId": leaderboard_id, "count": count}, enums=enums)
        return await self._post(endpoint="getGuildLeaderboard", payload=payload, decode=decode)

    # alias for non PEP usage of direct endpoint calls
    getGuildLeaderboard = _deprecated_method_alias(get_guild_leaderboard)

    async def get_name_spaces(self, only_compatible: bool = False, enums: bool = False) -> dict[str, Any]:
        """Fetches namespaces based on the specified filter criteria.

        .. deprecated:: 2.10
            The ``/getNameSpaces`` route has been removed from the Comlink service, so current releases answer
            HTTP 404. The method still sends the same request and returns the same result against an older
            service, but emits a ``SwgohComlinkDeprecationWarning``. It will be removed in v3; there is no
            replacement.

        Args:
            only_compatible: Whether to return only compatible namespaces. [Default: False]
            enums: Whether to translate enum values to text. [Default: False]

        Returns:
            A dictionary containing the namespaces.

        Raises:
            SwgohComlinkClientError: When the service no longer has the route (HTTP 404).
            SwgohComlinkHTTPError: On any other HTTP error status.
            SwgohComlinkException: On any network or decoding error.
        """
        warnings.warn(
            "get_name_spaces() is deprecated: the /getNameSpaces route has been removed from the Comlink service. "
            "The method will be removed in v3 and there is no replacement.",
            SwgohComlinkDeprecationWarning,
            stacklevel=_stacklevel_outside_package(),
        )
        payload = {"payload": {"onlyCompatible": only_compatible}, "enums": enums}
        return cast(dict[str, Any], await self._post(endpoint="getNameSpaces", payload=payload))

    @overload
    async def get_segmented_content(
        self,
        content_name_space: str = "current",
        accept_language: str = "ENG_US",
        enums: Literal[False] = False,
        *,
        decode_as: None = None,
    ) -> wire.SegmentedContentResponse: ...

    @overload
    async def get_segmented_content(
        self,
        content_name_space: str = "current",
        accept_language: str = "ENG_US",
        enums: bool = False,
        *,
        decode_as: None = None,
    ) -> dict[str, Any]: ...

    @overload
    async def get_segmented_content(
        self,
        content_name_space: str = "current",
        accept_language: str = "ENG_US",
        enums: bool = False,
        *,
        decode_as: type[_T],
    ) -> _T: ...

    async def get_segmented_content(
        self,
        content_name_space: str = "current",
        accept_language: str = "ENG_US",
        enums: bool = False,
        *,
        decode_as: type[Any] | None = None,
    ) -> Any:
        """Retrieves segmented content from a specified namespace.

        Args:
            content_name_space: The content namespace to read. [Default: "current"]
            accept_language: The locale of the content. [Default: "ENG_US"]
            enums: Whether to translate enum values to text. [Default: False]
            decode_as: Keyword-only. A type to decode the response into in place of a dictionary, such as
                ``swgoh_comlink.models.SegmentedContentResponse`` or a type of your own that declares only the fields you read.
                Needs the optional ``msgspec`` extra. [Defaults to None]

        Returns:
            A dictionary containing the segmented content, described by
            ``swgoh_comlink.wire.SegmentedContentResponse`` when ``enums`` is False. With ``decode_as``, an instance of that type.

        Raises:
            SwgohComlinkDecodeError: With ``decode_as``, when the response does not match the type.
            ImportError: With ``decode_as``, when msgspec is not installed. No request is sent.
        """
        decode = body_decoder(decode_as)
        payload = {
            "payload": {"contentNameSpace": content_name_space, "acceptLanguage": accept_language},
            "enums": enums,
        }
        return await self._post(endpoint="getSegmentedContent", payload=payload, decode=decode)

    # ── Health checks ────────────────────────────────────────────────────

    async def get_livez(self) -> dict[str, Any]:
        """Check that the Comlink service process is alive (``GET /livez``).

        The probe is a single attempt: it is never retried and never paced, whatever the client's retry policy,
        so an unhealthy service is reported at once.

        Returns:
            The decoded JSON body, ``{"status": "ok"}`` when the service is alive.

        Raises:
            SwgohComlinkHTTPError: When the service answers with an HTTP error status. Subclasses identify
                rate refusals, HTTP 503 and 4xx.
            SwgohComlinkException: On any network or decoding error.
        """
        return cast(dict[str, Any], await self._send("GET", "livez", None, False, None))

    async def get_readyz(self) -> dict[str, Any]:
        """Check that the Comlink service is ready to answer game requests (``GET /readyz``).

        The probe is a single attempt: it is never retried and never paced, whatever the client's retry policy,
        so a service that is still starting up raises ``SwgohComlinkUnavailableError`` (HTTP 503) at once.

        Returns:
            The decoded JSON body, ``{"status": "ok"}`` when the service is ready.

        Raises:
            SwgohComlinkHTTPError: When the service answers with an HTTP error status. Subclasses identify
                rate refusals, HTTP 503 and 4xx.
            SwgohComlinkException: On any network or decoding error.
        """
        return cast(dict[str, Any], await self._send("GET", "readyz", None, False, None))

    # ── Helper methods ───────────────────────────────────────────────────

    async def get_latest_game_data_version(self, refresh: bool = False) -> dict[str, Any]:
        """Get the latest game data and language bundle versions.

        Results are served from the instance version cache (see ``version_cache_ttl``).

        Args:
            refresh: When True, bypass the cache and fetch fresh values from /metadata.

        Returns:
            Dictionary with 'game' and 'language' version strings.
        """
        versions = await self._get_versions(refresh=refresh)
        return {"game": versions.require_game(), "language": versions.require_language()}

    # alias for shorthand call
    getVersion = _deprecated_method_alias(get_latest_game_data_version)
