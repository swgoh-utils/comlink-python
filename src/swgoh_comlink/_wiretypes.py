# coding=utf-8
"""The wire types under names that are safe in annotations read at runtime.

The classes of :mod:`swgoh_comlink.wire` are ``TypedDict``s: to a type checker each describes a response, and
at runtime a value of one is a plain ``dict``. Importing ``wire`` with the package would build its several
hundred classes in every program, including the ones that never look at a type, so the package's own
signatures name them through this module instead:

* a type checker sees the real classes;
* ``typing.get_type_hints()`` and ``inspect.signature(..., eval_str=True)`` see ``dict``, which is what the
  value is.

Name a wire type in a function signature through this module, not through a ``TYPE_CHECKING``-only import of
``wire``: such an import makes the annotation fail with ``NameError`` when it is evaluated.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .wire import Guild as WireGuild
    from .wire import PlayerProfile as WirePlayerProfile
    from .wire import Unit as WireUnit
else:
    WireGuild = WirePlayerProfile = WireUnit = dict

__all__ = ["WireGuild", "WirePlayerProfile", "WireUnit"]
