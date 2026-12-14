"""Constants and plain helpers shared by the unit tests. Fixtures are in ``conftest.py``.

Test modules cannot import from one another (there are no packages under ``tests/`` and pytest runs in
importlib mode), so anything more than one of them needs lives here and is imported by name.
"""

from __future__ import annotations

import hashlib
import hmac
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

from swgoh_comlink import SwgohComlink, SwgohComlinkAsync
from swgoh_comlink._http import httpx
from swgoh_comlink.migrate._scanner import Finding, scan_file

Client = SwgohComlink | SwgohComlinkAsync
Call = Callable[..., Awaitable[Any]]
MakeComlink = Callable[..., Client]

# Where the ``make_comlink`` and ``run`` fixtures point their clients, and so where tests mock routes.
URL = "http://localhost:3000"
STATS_URL = "http://localhost:3223"
PLAYER_URL = f"{URL}/player"

BASE_LOGGER = "swgoh_comlink._base"


async def close_client(client: Client) -> None:
    """Close either kind of client."""
    if isinstance(client, SwgohComlinkAsync):
        await client.aclose()
    else:
        client.close()


def refused() -> httpx.ConnectError:
    """The HTTP package's error for a refused connection, with the OS error behind it."""
    error = httpx.ConnectError("[Errno 61] Connection refused")
    error.__cause__ = ConnectionRefusedError(61, "Connection refused")
    return error


def kwargs_id(kwargs: dict[str, Any]) -> str:
    """A test id that names the arguments, such as ``url=http://localhost:3000,port=4000``."""
    return ",".join(f"{name}={value}" for name, value in kwargs.items())


def hmac_signature(secret_key: str, x_date: str, method: str, target: bytes, body: bytes) -> str:
    """The HMAC signature Comlink expects for a request sent at *x_date* to *target* (path and query) with *body*."""
    signature = hmac.new(secret_key.encode(), digestmod=hashlib.sha256)
    signature.update(x_date.encode())
    signature.update(method.encode())
    signature.update(target)
    signature.update(hashlib.md5(body).hexdigest().encode())  # noqa: S324
    return signature.hexdigest()


def unit_def_id(unit: dict[str, Any]) -> str:
    """The base id of a raw roster unit, without the rarity suffix of its ``definitionId``."""
    return unit["definitionId"].split(":")[0]


# ── swgoh-migrate ───────────────────────────────────────────────────────


def scan_source(tmp_path: Path, source: str) -> list[Finding]:
    """What the migrate scanner finds in a file holding *source*."""
    path = tmp_path / "code.py"
    path.write_text(source, encoding="utf-8")
    return scan_file(path)


def finding_hits(tmp_path: Path, source: str) -> list[tuple[int, str]]:
    """``(line, rule id)`` of every finding in *source*."""
    return [(f.line_number, f.rule.id) for f in scan_source(tmp_path, source)]


def finding_ids(tmp_path: Path, source: str) -> set[str]:
    return {f.rule.id for f in scan_source(tmp_path, source)}
