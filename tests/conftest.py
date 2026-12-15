from __future__ import annotations

import json
import os
import shutil
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

if TYPE_CHECKING:
    from tests.http_mock import HTTPMock

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
RESOURCES = ROOT / "tests" / "resources"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


@pytest.fixture(scope="session")
def game_data() -> dict[str, Any]:
    """StatCalc game data from tests/resources/gameData.json, parsed once per session. Do not mutate."""
    return json.loads((RESOURCES / "gameData.json").read_text())["data"]


@pytest.fixture(scope="session")
def player() -> dict[str, Any]:
    """The 386-unit example player from tests/resources, parsed once per session. Do not mutate; deep-copy it first."""
    return json.loads((RESOURCES / "example-player.json").read_text())


def pytest_collection_modifyitems(config, items):
    run_integration = os.getenv("RUN_INTEGRATION_TESTS", "").lower() in {"1", "true", "yes"}
    run_parity = os.getenv("RUN_PARITY_TESTS", "").lower() in {"1", "true", "yes"}
    run_exhaustive = os.getenv("RUN_EXHAUSTIVE_TESTS", "").lower() in {"1", "true", "yes"}
    has_node = shutil.which("node") is not None

    skip_integration = pytest.mark.skip(reason="integration test; set RUN_INTEGRATION_TESTS=1 to run")
    skip_parity = pytest.mark.skip(reason="parity test; requires RUN_PARITY_TESTS=1 and node")
    skip_exhaustive = pytest.mark.skip(reason="exhaustive test; set RUN_EXHAUSTIVE_TESTS=1 to run")

    for item in items:
        if "integration" in item.keywords and not run_integration:
            item.add_marker(skip_integration)
        if "parity" in item.keywords and (not run_parity or not has_node):
            item.add_marker(skip_parity)
        if "exhaustive" in item.keywords and not run_exhaustive:
            item.add_marker(skip_exhaustive)


@pytest.fixture(autouse=True)
def no_ambient_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    """Start every test with none of the HMAC key variables set, whatever the outer shell exports.

    A client built without keys reads them from the environment, so a key exported by the shell would switch
    signing on, or raise the deprecation warning for the old names, in tests that expect neither.
    """
    for name in ("COMLINK_ACCESS_KEY", "COMLINK_SECRET_KEY", "ACCESS_KEY", "SECRET_KEY"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def http_mock(monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest) -> Iterator[HTTPMock]:
    """Mock every request the clients send. Checked at teardown; see ``tests/http_mock.py`` for the rules."""
    # Imported here, not at the top: the sys.path setup above has to run first.
    from swgoh_comlink._http import httpx
    from tests.http_mock import HTTPMock

    options: dict[str, Any] = {}
    for marker in request.node.iter_markers("http_mock"):
        options = marker.kwargs | options  # the marker closest to the test wins
    mock = HTTPMock(**options)

    def handle(_transport: httpx.HTTPTransport, req: httpx.Request) -> httpx.Response:
        return mock._handle(req)

    async def handle_async(_transport: httpx.AsyncHTTPTransport, req: httpx.Request) -> httpx.Response:
        return await mock._handle_async(req)

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", handle)
    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", handle_async)
    yield mock
    mock._verify()
