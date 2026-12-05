"""The HTTP package behind both clients: httpx2, or the deprecated legacy httpx.

Every module imports ``httpx`` from here, so one process always uses one package: clients, exception
checks and rebuilt responses never mix httpx and httpx2 types.
"""

from __future__ import annotations

import os
from types import ModuleType
from typing import TYPE_CHECKING, Literal

Backend = Literal["httpx2", "httpx"]
ENV_VAR = "SWGOH_COMLINK_HTTP_BACKEND"


def _select(requested: str | None) -> tuple[ModuleType, Backend, str | None]:
    """Import the backend *requested* (``None`` or ``""`` for the default).

    Returns:
        The module, its backend name, and why the legacy package is in use (``None`` on httpx2).
    """
    if requested not in (None, "", "httpx2", "httpx"):
        raise ImportError(f"{ENV_VAR} must be 'httpx2' or 'httpx', got {requested!r}.")
    if requested == "httpx":
        reason = f"{ENV_VAR}=httpx is set"
    else:
        try:
            import httpx2
        except ImportError:
            reason = "httpx2 is not installed"
        else:
            return httpx2, "httpx2", None
    import httpx  # neither package available: let this ImportError propagate

    if httpx.__name__ == "httpx2":  # the application called httpx2.alias_httpx()
        return httpx, "httpx2", None
    return httpx, "httpx", reason


if TYPE_CHECKING:
    import httpx2 as httpx

    BACKEND: Backend
    LEGACY_REASON: str | None
else:
    httpx, BACKEND, LEGACY_REASON = _select(os.environ.get(ENV_VAR))
