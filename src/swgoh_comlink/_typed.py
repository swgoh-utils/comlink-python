# coding=utf-8
"""Decoding a response body straight into a caller's type, for the clients' ``decode_as=`` argument.

msgspec does the decoding. It is an optional dependency and is imported only when ``decode_as`` is used, so the
package installs and imports without it.
"""

from __future__ import annotations

import dataclasses
import functools
from collections.abc import Callable
from typing import Any, Union, is_typeddict

from .exceptions import SwgohComlinkDecodeError, SwgohComlinkTypeError

__all__ = ["body_decoder"]

# The module of the generated models, whose classes give every attribute a default.
_MODELS_MODULE = f"{__package__}.models"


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
    """A Struct type for a body that holds a *target* under *key*, such as ``{"guild": {...}}``.

    The field is left unset when the body has no such key, which tells a bare value from a wrapped one.
    """
    msgspec = _msgspec()
    return msgspec.defstruct("_Envelope", [(key, Union[target, msgspec.UnsetType], msgspec.UNSET)])  # noqa: UP007


def _declared_keys(target: Any) -> frozenset[str]:
    """The response keys *target* declares, or none when it is not a class with named fields."""
    if (encoded := getattr(target, "__struct_encode_fields__", None)) is not None:
        return frozenset(encoded)
    if dataclasses.is_dataclass(target):
        return frozenset(field.name for field in dataclasses.fields(target))
    if is_typeddict(target):
        return frozenset(target.__annotations__)
    return frozenset()


def body_decoder(target: Any | None, unwrap: str | None = None) -> Callable[[bytes], Any] | None:
    """A function that decodes a response body into *target*, or ``None`` when *target* is ``None``.

    Calling this is what imports msgspec and checks *target*, so a missing package or a value msgspec cannot
    decode into is reported before any request is sent.

    A generated model gives every attribute a default, so by itself it would decode any JSON object, such
    as another endpoint's response, into an instance that holds nothing. A body that has keys, none of them
    one the model declares, is therefore refused. An empty object is still decoded.

    Args:
        target: The type to decode into: anything msgspec decodes, such as a ``msgspec.Struct``, a dataclass or
            a ``TypedDict``. ``None`` selects the clients' plain JSON decoding.
        unwrap: A key the service may wrap the value in. A body that has the key decodes the value under it,
            and a body without it is decoded whole. A *target* that declares the key itself describes the
            wrapper, so the body is decoded whole for it too.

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
    # A class is named as it is written. Anything else, such as dict[str, str] or Unit | None, is shown
    # whole: its __name__, where it has one, leaves the parameters out.
    name = target.__name__ if isinstance(target, type) else repr(target)
    try:
        msgspec.json.Decoder(target)
    except (TypeError, NameError) as exc:
        # NameError is an annotation in the type that names something undefined.
        raise SwgohComlinkTypeError(f"decode_as={name} is not a type msgspec can decode into: {exc}") from exc

    declared = _declared_keys(target)
    if unwrap in declared:
        unwrap = None
    # Only the generated models are checked for an unrelated body. A caller's own type already says what it
    # requires, by which of its fields have no default.
    empty = target() if declared and getattr(target, "__module__", None) == _MODELS_MODULE else None

    def check_keys(body: bytes) -> None:
        """Refuse *body* when it is an object with keys, none of which *target* declares."""
        keys = msgspec.json.decode(body, type=dict[str, msgspec.Raw])
        if keys and declared.isdisjoint(keys):
            raise msgspec.ValidationError(
                f"the response is an object that has none of the keys {name} declares. "
                "Check that this is the class for the method called"
            )

    def decode(content: bytes) -> Any:
        try:
            decoded = msgspec.UNSET
            if unwrap is not None:
                decoded = getattr(msgspec.json.decode(content, type=_envelope(target, unwrap)), unwrap)
            wrapped = decoded is not msgspec.UNSET
            if not wrapped:
                # The module-level function keeps no state between calls, so one target can be decoded on
                # several threads at once.
                decoded = msgspec.json.decode(content, type=target)
            if empty is not None and decoded == empty:
                # Nothing was read. The keys are looked at only now, so that a response which decoded
                # normally is not scanned a second time.
                body = msgspec.json.decode(content, type=dict[str, msgspec.Raw])[unwrap] if wrapped else content
                check_keys(bytes(body))
            return decoded
        except msgspec.DecodeError as exc:
            # msgspec names the position or the field path, and never quotes the body.
            raise SwgohComlinkDecodeError(f"The service response could not be decoded as {name}: {exc}") from exc

    return decode
