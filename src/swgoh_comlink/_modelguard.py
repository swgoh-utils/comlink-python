"""A clear error for a ``decode_as`` model passed to a function that reads dictionaries.

:class:`~swgoh_comlink.StatCalc` and the helper functions read a response by Comlink's keys, and the
calculator writes its results into the unit it is given. A model from :mod:`swgoh_comlink.models` has
attributes instead of keys and cannot take new ones, so neither works on it. Without this check the mistake
surfaces as ``AttributeError: 'Unit' object has no attribute 'get'`` from somewhere inside the function.

msgspec is an optional dependency and is not imported here: a model is recognised by the
``__struct_fields__`` attribute that every ``msgspec.Struct`` class has.
"""

from __future__ import annotations

import functools
import inspect
from collections.abc import Callable
from typing import Any, NoReturn, ParamSpec, TypeVar, cast

from .exceptions import SwgohComlinkTypeError

__all__ = ["rejects_models"]

_P = ParamSpec("_P")
_R = TypeVar("_R")


def _model_class(value: object) -> type | None:
    """The class of *value* if it is a model, or of its first item if it is a list or tuple that starts with one."""
    if type(value) in (list, tuple) and value:
        value = cast(Any, value)[0]
    cls = type(value)
    return cls if hasattr(cls, "__struct_fields__") else None


def _refuse(
    func: Callable[..., Any], args: tuple[Any, ...], kwargs: dict[str, Any], value: object, cls: type
) -> NoReturn:
    """Raise the error for *value*, an argument of *func* that is a *cls* model or a list of them."""
    try:
        bound = inspect.signature(func).bind_partial(*args, **kwargs).arguments
    except (TypeError, ValueError):  # the call does not fit the signature, so the argument cannot be named
        bound = {}
    name = next((f"'{param}'" for param, given in bound.items() if given is value), "an argument")
    many = type(value) in (list, tuple)
    what = f"a list of msgspec models ({cls.__name__})" if many else f"a msgspec model ({cls.__name__})"
    raise SwgohComlinkTypeError(
        f"{getattr(func, '__name__', 'this function')}(): {name} is {what}, and this function reads dictionaries. "
        "Call the client method without decode_as, or convert the model first with msgspec.to_builtins()."
    )


def _check(func: Callable[..., Any], args: tuple[Any, ...], kwargs: dict[str, Any]) -> None:
    """Raise if one of the arguments is a model or a list of models."""
    for value in (*args, *kwargs.values()) if kwargs else args:
        if (cls := _model_class(value)) is not None:
            _refuse(func, args, kwargs, value, cls)


def rejects_models(func: Callable[_P, _R]) -> Callable[_P, _R]:
    """Make *func* raise :class:`SwgohComlinkTypeError` when an argument is a model or a list of models.

    The check runs before the function body, so the error names the function the caller used and the
    argument at fault. On a call that passes dictionaries it costs one type lookup per argument.
    """
    if inspect.iscoroutinefunction(func):

        @functools.wraps(func)
        async def async_wrapper(*args: _P.args, **kwargs: _P.kwargs) -> Any:
            _check(func, args, kwargs)
            return await func(*args, **kwargs)

        return cast(Callable[_P, _R], async_wrapper)

    @functools.wraps(func)
    def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> _R:
        _check(func, args, kwargs)
        return func(*args, **kwargs)

    return wrapper
