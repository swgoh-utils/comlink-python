"""
get_latest_game_data_version.py
Script to illustrate the basic usage of the async swgoh_comlink wrapper library
"""

import asyncio

# import the SwgohComlinkAsync class from the swgoh_comlink module
from swgoh_comlink import SwgohComlinkAsync


async def main():
    # create an instance of a SwgohComlinkAsync object
    async with SwgohComlinkAsync() as comlink:
        """
        # Call the get_latest_game_data_version() helper function of the SwgohComlinkAsync instance to retrieve a simple
        # dictionary containing the current game data and language bundle version strings.

        The result is a dictionary with the following two keys:

        {'game': '0.32.1:B4nCO_VUS8-DvSQOrgTm0w', 'language': '-kVUobbdRleiHUoQu_DA2Q'}

        """
        current_game_version = await comlink.get_latest_game_data_version()

        print(f"{current_game_version}")
        # The versions are cached on the client for version_cache_ttl seconds (an hour by default). Pass
        # refresh=True to fetch them again. The old short alias, getVersion(), is deprecated and is removed in v3.

        current_versions = await comlink.get_latest_game_data_version(refresh=True)
        print(f"{current_versions}")


asyncio.run(main())
