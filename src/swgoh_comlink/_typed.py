# coding=utf-8
"""Decoding a response body straight into a caller's type, for the clients' ``decode_as=`` argument.

msgspec does the decoding. It is an optional dependency and is imported only when ``decode_as`` is used, so the
package installs and imports without it.
"""

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import Any

from .exceptions import SwgohComlinkDecodeError, SwgohComlinkTypeError

__all__ = ["body_decoder"]


def _msgspec() -> Any:
    """The msgspec module, or an ``ImportError`` that says how to install it."""
    try:
        import msgspec
    except ImportError as exc:
        raise ImportError(
            "decode_as= needs the msgspec package, an optional dependency: install swgoh_comlink[msgspec]."
        ) from exc
    return msgspec


@functools.lru_cache(maxsize=64)
def _envelope(target: Any, key: str) -> Any:
    """A Struct type for a body that holds a *target* under *key*, such as ``{"guild": {...}}``."""
    return _msgspec().defstruct("_Envelope", [(key, target | None, None)])


def body_decoder(target: Any | None, unwrap: str | None = None) -> Callable[[bytes], Any] | None:
    """A function that decodes a response body into *target*, or ``None`` when *target* is ``None``.

    Calling this is what imports msgspec and checks *target*, so a missing package or a value msgspec cannot
    decode into is reported before any request is sent.

    Args:
        target: The type to decode into: anything msgspec decodes, such as a ``msgspec.Struct``, a dataclass or
            a ``TypedDict``. ``None`` selects the clients' plain JSON decoding.
        unwrap: A key the service may wrap the value in. A body holding a non-null value under it decodes
            that value; any other body is decoded whole.

    Raises:
        ImportError: msgspec is not installed.
        SwgohComlinkTypeError: *target* is not a type msgspec can decode into.
    """
    if target is None:
        return None
    if isinstance(target, str):
        raise SwgohComlinkTypeError(
            f"decode_as={target!r} is a string. Pass the class itself, not its name: "
            "for example decode_as=models.PlayerProfile, after `from swgoh_comlink import models`."
        )
    msgspec = _msgspec()
    name = getattr(target, "__name__", None) or repr(target)
    try:
        msgspec.json.Decoder(target)
    except TypeError as exc:
        raise SwgohComlinkTypeError(f"decode_as={name} is not a type msgspec can decode into: {exc}") from exc

    def decode(content: bytes) -> Any:
        try:
            if unwrap is not None:
                inner = getattr(msgspec.json.decode(content, type=_envelope(target, unwrap)), unwrap)
                if inner is not None:
                    return inner
            # The module-level function keeps no state between calls, so one target can be decoded on several
            # threads at once.
            return msgspec.json.decode(content, type=target)
        except msgspec.DecodeError as exc:
            # msgspec names the position or the field path, and never quotes the body.
            raise SwgohComlinkDecodeError(f"The service response could not be decoded as {name}: {exc}") from exc

    return decode
