# coding=utf-8
from __future__ import annotations

import logging

from swgoh_comlink._base import CachedEnums
from swgoh_comlink.exceptions import (
    SwgohComlinkClientError,
    SwgohComlinkConnectionError,
    SwgohComlinkConnectTimeoutError,
    SwgohComlinkDecodeError,
    SwgohComlinkDeprecationWarning,
    SwgohComlinkException,
    SwgohComlinkHTTPError,
    SwgohComlinkRateLimitError,
    SwgohComlinkTimeoutError,
    SwgohComlinkTransportError,
    SwgohComlinkTypeError,
    SwgohComlinkUnavailableError,
    SwgohComlinkValueError,
)
from swgoh_comlink.retry import RetryPolicy
from swgoh_comlink.StatCalc import GameDataBuilder, GameDataBuilderAsync, StatCalc, StatCalcAsync
from swgoh_comlink.swgoh_comlink import SwgohComlink
from swgoh_comlink.swgoh_comlink_async import SwgohComlinkAsync
from swgoh_comlink.version import __version__
from swgoh_comlink.version import __version__ as version

__all__ = [
    "CachedEnums",
    "GameDataBuilder",
    "GameDataBuilderAsync",
    "RetryPolicy",
    "StatCalc",
    "StatCalcAsync",
    "SwgohComlink",
    "SwgohComlinkAsync",
    "SwgohComlinkClientError",
    "SwgohComlinkConnectionError",
    "SwgohComlinkConnectTimeoutError",
    "SwgohComlinkDecodeError",
    "SwgohComlinkDeprecationWarning",
    "SwgohComlinkException",
    "SwgohComlinkHTTPError",
    "SwgohComlinkRateLimitError",
    "SwgohComlinkTimeoutError",
    "SwgohComlinkTransportError",
    "SwgohComlinkTypeError",
    "SwgohComlinkUnavailableError",
    "SwgohComlinkValueError",
    "__version__",
    "version",
]

# Follow Python best practice for library logging:
# Only add NullHandler so the application controls all logging configuration.
# See: https://docs.python.org/3/howto/logging.html#configuring-logging-for-a-library
logging.getLogger(__name__).addHandler(logging.NullHandler())
