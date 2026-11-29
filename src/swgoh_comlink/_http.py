"""The HTTP package behind both clients and StatCalc.

Every module imports ``httpx`` from here rather than directly, so the package the library runs on is chosen in one
place and a process never mixes the types of two HTTP packages. The tests import it from here too, so their mocks
and exception types always match the clients'.
"""

import httpx

__all__ = ["httpx"]
