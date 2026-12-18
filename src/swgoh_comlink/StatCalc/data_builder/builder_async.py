"""Asynchronous GameDataBuilderAsync."""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING, Any

from ...exceptions import SwgohComlinkClientError
from ._builder_base import (
    _ERA_ITEMS,
    _NO_ERA_DATA_WARNING,
    _REQUIRED_ITEMS,
    GameDataBuilderBase,
    _items_param,
)

if TYPE_CHECKING:
    from swgoh_comlink import SwgohComlinkAsync

logger = logging.getLogger(__name__)


class GameDataBuilderAsync(GameDataBuilderBase):
    """Build StatCalc game data from a running Comlink service (async).

    Args:
        client: An active ``SwgohComlinkAsync`` instance used to fetch raw
            game data.

    Example::

        from swgoh_comlink import SwgohComlinkAsync, StatCalcAsync
        from swgoh_comlink.StatCalc.data_builder import GameDataBuilderAsync

        async with SwgohComlinkAsync() as comlink:
            game_data = await GameDataBuilderAsync(comlink).build()
            calc = StatCalcAsync(game_data=game_data)
    """

    def __init__(self, client: SwgohComlinkAsync) -> None:
        self._client = client

    async def build(self) -> dict[str, Any]:
        """Fetch game data from Comlink and transform it.

        Eras and Overcharge are included when the service serves them (Comlink 4.6.0 or
        later). An older service rejects that request; the game data is then fetched and
        built without them, and a warning is logged.

        The transformation is CPU-bound, so it runs in a worker thread and
        the event loop keeps running.

        Returns:
            Dict suitable for ``StatCalcAsync(game_data=...)`` or
            ``StatCalc.set_game_data()``.
        """
        logger.info("Fetching game data from Comlink (items=%d)", _REQUIRED_ITEMS | _ERA_ITEMS)
        try:
            raw = await self._client.get_game_data(
                items=_items_param(_REQUIRED_ITEMS | _ERA_ITEMS), include_pve_units=False
            )
        except SwgohComlinkClientError as error:
            # An older Comlink answers the unknown Overcharge bit with HTTP 400.
            if error.status != 400:
                raise
            logger.warning(_NO_ERA_DATA_WARNING)
            raw = await self._client.get_game_data(items=_items_param(_REQUIRED_ITEMS), include_pve_units=False)
        return await asyncio.to_thread(self._build_game_data, raw)
