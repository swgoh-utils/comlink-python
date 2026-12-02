"""
get_latest_game_data_version.py
Script to illustrate the basic usage of the swgoh_comlink wrapper library
"""

# import the SwgohComlink class from the swgoh_comlink module
from swgoh_comlink import SwgohComlink

# create an instance of a SwgohComlink object
comlink = SwgohComlink()

"""
# Call the get_latest_game_data_version() helper function of the SwgohComlink instance to retrieve a simple
# dictionary containing the current game data and language bundle version strings.

The result is a dictionary with the following two keys:

{'game': '0.32.1:B4nCO_VUS8-DvSQOrgTm0w', 'language': '-kVUobbdRleiHUoQu_DA2Q'}

"""
current_game_version = comlink.get_latest_game_data_version()

print(f"{current_game_version}")
# The versions are cached on the client for version_cache_ttl seconds (an hour by default). Pass
# refresh=True to fetch them again. The old short alias, getVersion(), is deprecated and is removed in v3.

current_versions = comlink.get_latest_game_data_version(refresh=True)
print(f"{current_versions}")
