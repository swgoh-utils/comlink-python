# Migration Guide

This guide covers the changes needed when upgrading from `swgoh_comlink` **v1.x** (the `requests`-based release)
to v2, which introduces async support and `StatCalc`, followed by the changes in later v2 releases. v2.0 to v2.9
ran on `httpx`; v2.10 moved to `httpx2` (see [section 11](#11-v210-httpx2-replaces-httpx)).

## Upgrading to 2.10

Upgrading from v2.9 to v2.10 needs no code changes for most programs. This section lists
what is new, then what behaves differently, so you can check your own code against it. The
move from `httpx` to `httpx2` has its own section: [v2.10: httpx2 replaces
httpx](#11-v210-httpx2-replaces-httpx).

### What is new

- Network failures raise `SwgohComlinkTransportError` and its subclasses, which say whether the
  request was sent. See [Errors](errors.md).
- New `timeout` and `game_data_timeout` arguments, and a check of `url` when the client is
  built. See [Configuration](configuration.md).
- `RetryPolicy(retry_connect_errors=True)` retries a failure to connect. See
  [Retries and Rate Limits](retries.md).
- `get_livez()` and `get_readyz()` on both clients: health probes that are never retried.
- `items` accepts any capitalisation of a collection name, and warns about a name it does
  not know. See [Fetching Game Data](game-data.md).
- `StatCalcAsync` runs `acalc_*` calls on its own worker threads, with a `max_workers`
  argument, `aclose()`, `async with` and `aset_game_data()`. `calc_ship_stats()` no longer
  needs a crew that went through `calc_char_stats()` first. See the
  [StatCalc API](api/statcalc.md#async-usage-statcalcasync).
- `swgoh_comlink.__version__`, and every exception class importable from `swgoh_comlink`.
  Both clients have explicit constructor signatures, so type checkers see the real arguments.
- `swgoh-migrate` gains `--fail-on`, `--format json`, `--ignore` and `--list-rules`. See
  [Deprecations](deprecations.md#finding-them-with-swgoh-migrate).
- `get_gac_brackets(limit=n)` costs about `n` requests, and `get_function_name()` is about
  4,000 times cheaper.

### What changed behaviour

| What | Before (v2.9) | After (v2.10) | What to do |
|------|---------------|---------------|------------|
| Network failure | Raised the bare `SwgohComlinkException`. `exc.args[0]` was the HTTP library's exception, and `str(exc)` its text. | Raises `SwgohComlinkTransportError` or a subclass. `exc.args[0]` is a message string such as `POST /player to http://localhost:3000 failed: connection refused (...)`. The HTTP library's exception is `exc.__cause__`. | Read `exc.__cause__` where you read `exc.args[0]`. `except SwgohComlinkException` still catches it; a test such as `type(exc) is SwgohComlinkException` no longer matches, so use `isinstance`. |
| `url` and `host` | Any `url` string was accepted when the client was built, such as `"localhost:3000"`, and failed on the first call. `host="::1"` raised `httpx2.InvalidURL`. | `url` must be an `http` or `https` URL with a host, or the constructor raises `SwgohComlinkValueError`. IPv6 hosts are bracketed, so `host="::1"` works. | Add the scheme to a `url` that lacks one. |
| A wrong-case `items` name | `get_game_data(items="units")` did not match `UNITS`, sent `-1` and fetched every collection. | The name matches whatever its case, so the call fetches only `units`. | Nothing, unless your code relied on getting everything: pass `DataItems.ALL`. |
| An unrecognised `items` name | Sent `-1` silently. | Sends `-1` and emits a `SwgohComlinkDeprecationWarning` naming the input and close matches. It raises in v3. | Fix the spelling. |
| `Constants.get()` and `Constants.get_names()` | `get()` matched the exact spelling only, and raised a bare `TypeError` for a non-string. `get_names()` listed 169 names, including 13 lookup tables (`LEAGUES`, `STATS`, `MAX_VALUES` and others) and `ALL` twice. | `get()` is case-insensitive, trying the exact spelling first, and raises `SwgohComlinkTypeError` (still a `TypeError`) for a non-string. `get_names()` lists the 155 names that `get()` resolves, each once. | Read lookup tables as attributes (`Constants.LEAGUES`), not through `get_names()`. |
| `get_unit_from_skill()` | Returned the first unit whose `skillReference` held the skill id as any value. | Matches `skillReference[].skillId` only and prefers the playable unit over a non-playable variant that references the same skill, such as a `PVE_` mirror or an event copy. | Expect a different unit for some skills, and check code that relied on the first match. |
| `get_omicron_breakdown()` labels | `OMICRON_MODE` named 10 modes. An unnamed mode was labelled `"Mode <n>"`. | `OMICRON_MODE` names all 18 modes. Modes 2, 3, 5, 6, 10, 13, 16 and 17 have names; the existing labels are unchanged. | Update code that matches `"Mode 2"` and the like. |
| Omicron helpers | `get_omicron_skills()`, `get_omicron_skill_tier()` and `is_omicron_skill()` raised `KeyError` when a skill or tier left out a field they read: `omicronMode`, `isOmicronTier` or `id`. | They no longer raise. A mode name and its number select the same skills, so `enums=True` data works. | Remove a `KeyError` handler you added for this. |
| Other helper fixes | `get_current_gac_event()` raised `KeyError` for an event without `type`. `parse_swgoh_string()` wrote a closer such as `**` or `</b>` for a closing tag with nothing open, in `discord` and `web` output. `calc_current_stamina()` raised a bare `ValueError` for unreadable numbers and accepted negative values: `remainingStamina=-5` just after a refresh returned -5, and a negative `lastRefreshTime` was used as given. | `get_current_gac_event()` skips such events and reads the type as a number or a name. `parse_swgoh_string()` writes nothing for an unmatched closer in `discord` and `web` output; terminal output is unchanged. `calc_current_stamina()` raises `SwgohComlinkValueError` for both. The relic and upgrade cost helpers accept every enum spelling that the item helpers accept. | Catch `SwgohComlinkValueError` from `calc_current_stamina()`. |
| `StatCalcAsync()` without game data | `StatCalcAsync()` raised `TypeError`, and `StatCalcAsync(None)` downloaded the game data synchronously, blocking the event loop. | Both raise `SwgohComlinkValueError`, which names `await StatCalcAsync.create()`. | Use `await StatCalcAsync.create()`. |
| Concurrent `acalc_*` calls | Each call ran through `asyncio.to_thread`, on the event loop's default executor, alongside any other work that used it. | Calls run on the calculator's own worker threads (`swgoh-statcalc_<n>`). With the GIL there is one, so concurrent calls on one calculator queue and run one at a time. `asyncio.gather` over them gives no speedup, but the event loop stalls far less: in one measurement on one machine, the worst stall for 20 gathered players fell from about 350 ms to about 22 ms, with the same total time; your figures will vary. On a free-threaded build the default is one worker per CPU, at most 8. | Set `max_workers` if you want a different count. Call `aclose()` or use `async with` when you are done; it is optional. |
| Decorated async helpers | `func_timer` and `func_debug_logger` on an `async def` timed only the creation of the coroutine, and logged the coroutine object. A wrong call raised at the call. | They time and log the awaited call, and keep the function's signature for type checkers. A wrong call raises when awaited. A decorated sync function formats nothing when `DEBUG` is off, and a logged result is cut at 2,000 characters. | Move the `await` inside a `try` that guarded only the call. |
| `get_gac_brackets(limit=n)` | Searched for the last bracket, then fetched every bracket up to `limit`: about `n` plus 12 to 17 requests, empty brackets in the gaps included. The async helper fetched in batches of 50. | Skips the search and requests brackets from 0 until `limit` is reached or one is empty, so it costs about `n` requests. On data with a gap, the result stops at the first empty bracket. The async helper requests in phases of 1, 2, 4 brackets with at most 12 requests at a time, so a limited scan of a big league can take longer. A scan with no `limit` returns what it did and still uses 50 at a time. | Do not rely on `limit` to step over an empty bracket. |
| Unparseable URLs and ports | An unparseable `url`, `stats_url`, `port` or `stats_port` usually raised `httpx2.InvalidURL`. Some, such as `http://[zz`, were accepted and failed on the first call. | It raises `SwgohComlinkValueError` when the client is built. | Catch `SwgohComlinkValueError` where you caught `InvalidURL`. |
| Unknown GAC league | `get_gac_brackets()` and `async_get_gac_brackets()` sent the name without a word. | They still send it as given, and log one `WARNING` for a league name that is not known. | Check the spelling when the result is empty. |
| `StatCalcAsync.create()` | Built the calculator on the event loop thread. | Runs the constructor, a subclass's `__init__` included, in a worker thread, and passes `max_workers` to it only when you give it. | A subclass whose `__init__` does not take `max_workers` still works unless you pass one. |
| Exports | `swgoh_comlink.helpers.Unit` was not exported. | `Unit` is exported from `swgoh_comlink.helpers`. | Nothing. |
| Smaller changes | The omicron helpers raised on a skill without `omicronMode` or an entry that is not a dict. In the upgrade cost helpers, a quantity string that is not an integer, such as `"2.0"`, raised a bare `ValueError`. `close()` and `aclose()` skipped the stats client if closing the main client failed. `swgoh-migrate` said nothing about files it could not tokenise or read. | A skill without `omicronMode` counts as mode 0, and entries that are not dicts are skipped. The upgrade cost helpers raise `SwgohComlinkValueError` for such a string (it is still a `ValueError`); a float such as `1.5` is still truncated. `close()` and `aclose()` close the stats client even when closing the main client fails. `swgoh-migrate` prints a note on stderr listing such files. | Nothing, unless you relied on the old behaviour. |
| `swgoh-migrate` exit code | `0` whatever it found, because no rule was an ERROR (`1` only for a path that does not exist). | `1` when it finds `Constants.<legacy name>` (DEP010, now an ERROR). | In CI, pick the threshold with `--fail-on`. See [Deprecations](deprecations.md#finding-them-with-swgoh-migrate). |
| `ACCESS_KEY` and `SECRET_KEY` warning | A plain `DeprecationWarning`, which Python hides outside `__main__`. | A `SwgohComlinkDeprecationWarning`, a `FutureWarning` that is shown by default. | A filter on `DeprecationWarning` no longer matches it. Rename the variables. |
| camelCase aliases | `getPlayer()` and the other aliases pointed at the base class's method, so a subclass override of `get_player()` was bypassed. | An alias calls the method on the instance, so it follows a subclass override, and it emits a `SwgohComlinkDeprecationWarning`. | Switch to the snake_case name. |
| Typed signatures | The decorator on `get_guild()` and `get_player_arena()` was typed `Callable[..., Any]`, so type checkers accepted any arguments and saw an `Any` result. | Type checkers see the real signature and reject the camelCase keywords `includeRecent=` and `playerDetailsOnly=`. They still work at runtime, with a warning. | Use `include_recent_guild_activity_info=` and `player_details_only=`. |
| `calc_roster_stats()` and unknown units | A unit missing from the game data was skipped without a word. | It is still skipped, and one `WARNING` per call logs how many and the first five ids. | Refresh the game data when you see it. |

### What now warns

These now emit a `SwgohComlinkDeprecationWarning`: the camelCase method aliases and keyword
arguments, `get_name_spaces()` (Comlink no longer has the route), an `items` name that does
not resolve, the `ACCESS_KEY` and `SECRET_KEY` variables, an `httpx.Limits` and the legacy
`httpx` package. They all keep working until v3. The
[Deprecations](deprecations.md) page lists each one with its replacement and the
`swgoh-migrate` rule that finds it.

## 1. Update dependencies

The HTTP library changed from `requests` to `httpx2` (`httpx` before v2.10).

```bash
# Remove the old dependency
pip uninstall requests

# Install the new version
pip install --upgrade swgoh_comlink
```

If your project pins dependencies, update your `requirements.txt` or `pyproject.toml`:

```diff
- requests>=2.32.4
+ httpx2>=2.16.2
```

`httpx2` is installed automatically as a dependency of `swgoh_comlink`, so in most cases
you only need to upgrade the package itself.

## 2. Update exception handling

v1.x let `requests.RequestException` escape on network failures. The client now
catches the transport errors raised by the HTTP library (`httpx2.RequestError`: connection
refused, timeouts, DNS failures) and re-raises them as `SwgohComlinkTransportError`
(a `SwgohComlinkException`; the subclasses of v2.10 say which kind of failure it was), so
code that caught the `requests` exception must catch `SwgohComlinkException`
instead. Do not switch it to `httpx2.RequestError`; that exception never reaches
your code.

```diff
  from swgoh_comlink import SwgohComlink
- import requests
+ from swgoh_comlink.exceptions import SwgohComlinkException

  comlink = SwgohComlink()
  try:
      player = comlink.get_player(allycode=245866537)
- except requests.RequestException as e:
+ except SwgohComlinkException as e:
      print(f"Network error: {e}")
```

To tell argument errors apart from service and network errors, catch the subclasses first:

```python
from swgoh_comlink import SwgohComlink
from swgoh_comlink.exceptions import (
    SwgohComlinkException,
    SwgohComlinkValueError,
    SwgohComlinkTypeError,
)

comlink = SwgohComlink()
try:
    player = comlink.get_player(allycode=245866537)
except SwgohComlinkValueError as e:
    print(f"Invalid argument value: {e}")
except SwgohComlinkTypeError as e:
    print(f"Invalid argument type: {e}")
except SwgohComlinkException as e:
    print(f"Comlink error: {e}")
```

The exception hierarchy is:

- `SwgohComlinkException` — base for all library errors
    - `SwgohComlinkValueError` (also inherits `ValueError`) — invalid argument values
    - `SwgohComlinkTypeError` (also inherits `TypeError`) — invalid argument types
    - `SwgohComlinkDecodeError` (also inherits `ValueError`) — a success response that is not JSON
    - `SwgohComlinkHTTPError` — comlink answered with an HTTP error status (v2.3+)
        - `SwgohComlinkRateLimitError` — HTTP 429 or the game's `Rate exceeded!`
        - `SwgohComlinkUnavailableError` — HTTP 503
        - `SwgohComlinkClientError` — any other 4xx
    - `SwgohComlinkTransportError` — a network failure (v2.10+)
        - `SwgohComlinkConnectionError` — no connection could be made
        - `SwgohComlinkTimeoutError` — a timeout ran out
        - `SwgohComlinkConnectTimeoutError` — both of the above

See [Errors](errors.md) for what each one means and [Exceptions](api/exceptions.md) for
the reference.

## 3. Update logging configuration

The `get_logger()` helper no longer accepts a `log_level` parameter and no longer
attaches handlers or sets log levels automatically. The library now follows Python best
practice by attaching only a `NullHandler` to the package root logger.

**Before:**

```python
from swgoh_comlink.globals import get_logger

logger = get_logger(__name__, log_level="DEBUG")  # auto-configured handler + level
```

**After:**

```python
import logging

logging.basicConfig(level=logging.DEBUG)  # configure logging in your application
```

Or target only the `swgoh_comlink` namespace:

```python
import logging

comlink_logger = logging.getLogger("swgoh_comlink")
comlink_logger.setLevel(logging.DEBUG)
comlink_logger.addHandler(logging.StreamHandler())
```

See [Logging](logging.md) for more examples including the built-in `LoggingFormatter`
and rotating file handlers.

## 4. Close the client when done

The new version uses persistent HTTP connection pools for better performance.
This means the client should be closed when you are finished with it.

**Context manager (recommended):**

```python
with SwgohComlink() as comlink:
    player = comlink.get_player(allycode=245866537)
# connections are closed automatically
```

**Manual close:**

```python
comlink = SwgohComlink()
try:
    player = comlink.get_player(allycode=245866537)
finally:
    comlink.close()
```

Existing code that does not call `close()` will still work — connections are cleaned up
on garbage collection — but explicitly closing is preferred to avoid resource warnings.

## 5. Helpers module refactoring

The monolithic `helpers.py` file has been refactored into a `helpers/` subpackage.
**All existing import paths continue to work** — a backward-compatible re-export shim
ensures no breaking changes.

### What moved

| Before | After (internal location) |
|--------|--------------------------|
| `helpers.py` (single file) | `helpers/` subpackage with focused modules |
| `Constants.STAT_ENUMS` | `helpers/_stat_data.STAT_ENUMS` (re-exported) |
| `Constants.STATS` | `helpers/_stat_data.STATS` (re-exported) |
| `StatCalc.STATS_NAME_MAP` | Now imports from `helpers/_stat_data.STATS` |

### Constants.get() changes

`Constants.get()` still works for all legacy PascalCase names (e.g., `"UnitDefinitions"`)
as well as the new UPPER_SNAKE_CASE `DataItems` names (e.g., `"UNITS"`):

```python
from swgoh_comlink.helpers import Constants

# All three forms still work:
Constants.get("UnitDefinitions")  # -> '137438953472' (legacy name)
Constants.get("UNITS")            # -> '137438953472' (DataItems name)
Constants.get("Segment1")         # -> '2097151' (class attribute)
```

**Recommendation:** Prefer using `DataItems` enum values directly for type safety, request
only the collections you need, and combine members with `|` — see
[GameDataItems server alignment](#9-gamedataitems-server-alignment) below:

```python
from swgoh_comlink.helpers import DataItems

items = DataItems.SKILL | DataItems.EQUIPMENT
data = comlink.get_game_data(items=items)
```

### Migration checker CLI

A CLI tool is included to scan your codebase for patterns that may need updating:

```bash
# Scan a project directory
python -m swgoh_comlink.migrate /path/to/your/project

# Or use the console script
swgoh-migrate /path/to/your/project

# Filter by severity and exclude directories
swgoh-migrate . --severity=WARNING --exclude .venv dist
```

The tool reports deprecated imports, removed APIs, and suggests replacements.

## 6. Subclass and internal API changes

These only matter if you subclass `SwgohComlink` or call private methods directly.

### Constructor inheritance

`SwgohComlink` and `SwgohComlinkAsync` now inherit from `SwgohComlinkBase`. The
constructor parameters are unchanged, but the subclass signature uses `**kwargs`:

```python
# Both still work:
comlink = SwgohComlink(url="http://myhost:3000")
comlink = SwgohComlink(host="myhost", port=3000)
```

### `_request()` signature

```diff
  def _request(
      self,
      method: str = "POST",
-     url_base: str | None = None,
      endpoint: str | None = None,
      payload: dict | list | None = None,
+     stats: bool = False,
+     timeout: float | None = None,
  ) -> dict | list:
```

- `url_base` was removed — the method now selects between `self.url_base` and
  `self.stats_url_base` based on the `stats` flag.
- `timeout` allows per-request timeout overrides.

### `_post()` signature

Same changes as `_request()` — `url_base` replaced by `stats` and `timeout`.

## 7. Removed sentinels

All sentinel objects (`OPTIONAL`, `NotSet`, `REQUIRED`, `MISSING`, `GIVEN`,
`MutualExclusiveRequired`) have been removed from `swgoh_comlink.helpers`.
Remove any sentinel imports from your code.

```diff
- from swgoh_comlink.helpers import (
-     REQUIRED,
-     MISSING,
-     GIVEN,
-     OPTIONAL,
-     NotSet,
-     MutualExclusiveRequired,
- )
```

Functions that previously used sentinel defaults now use standard Python
patterns: required parameters have no default, and optional parameters
default to `None`.

## 8. GAC bracket helpers

`get_gac_brackets()` and `async_get_gac_brackets()` have two changes:

1. The `limit` parameter changed from a sentinel default to `int` with default `0`
   (where `0` means "no limit"):

    ```diff
    - get_gac_brackets(comlink, league="KYBER", limit=OPTIONAL)
    + get_gac_brackets(comlink, league="KYBER", limit=0)
    ```

2. Bracket boundary discovery now uses exponential probing with binary search,
   reducing HTTP requests from O(n) to O(log n). The async variant also fetches
   brackets in parallel batches via `asyncio.gather`. No code changes are needed
   on your side — the return format is identical. v2.10 changes how
   `limit` scans; see [Upgrading to 2.10](#upgrading-to-210).

## 9. GameDataItems server alignment

`DataItems` and `Constants` were re-synced against the live `GameDataItemsEnum` that
`get_enums()` now exposes. Two practical impacts:

**`Segment2` and `Segment4` aggregate values changed.** If you hardcoded the integers
in your own code (rather than referencing the constants by name), update them:

| Constant | Old value | New value |
|----------|-----------|-----------|
| `DataItems.SEGMENT2` / `Constants.Segment2` | `68717379584` | `1125968624222208` |
| `DataItems.SEGMENT4` / `Constants.Segment4` | `281200098803712` | `7881024469991424` |

`SEGMENT1` (`2097151`) and `SEGMENT3` (`206158430208`) are unchanged.

Code that references the constant by name (`DataItems.SEGMENT2`, `Constants.Segment2`,
`Constants.get("Segment2")`) picks up the new values automatically.

**`get_game_data(items=...)` accepts any in-range bitmask.** Comlink accepts any
`items` value from 1 to 2<sup>53</sup> − 1, or `-1` (`DataItems.ALL`; the client sends
`-1` for it even on Python 3.15+, where `int(DataItems.ALL)` is 2<sup>53</sup> − 1) for everything,
so single collections (e.g. `DataItems.UNITS`), custom combinations and the
`SEGMENT1`–`SEGMENT4` aggregates all work. Out-of-range values are rejected with an
HTTP 400. Earlier versions of this guide advised against single-collection values;
the failures behind that advice were most likely caused by a since-fixed Comlink bug
in how CDN URLs were built, so upgrade Comlink if you still see them.

Combine members with `|` rather than `+`. Aliased members (e.g. `CONQUEST_DEFINITION`
and `ARTIFACT_DEFINITION`, which are both the `CONQUEST` bit) set a different bit when
added together.

**New members added** (from the live `GameDataItemsEnum`): `ABILITY_DECISION_TREE`,
`ERA_DEFINITION`, `UBS_UPDATE`. New legacy-name aliases: `AbilityDecisionTrees`,
`EraDefinitions`, `UBSUpdate`, `EpisodeDefinitions` (plural), `AccountLinking`.

## 10. v2.9 changes

Upgrading from v2.8 to v2.9.

- **`get_unit_stats(language=)` must be a language code.** A value that doesn't match
  `xx_yy` / `xxx_yy` (letters only, e.g. `eng_us`) now raises `SwgohComlinkValueError`
  instead of being passed through into the query string. A well-formed code that isn't in
  `Constants.LANGUAGES` logs a warning and is still sent. Case is unchanged.
- **HMAC keys move to `COMLINK_ACCESS_KEY` / `COMLINK_SECRET_KEY`.** Rename the
  `ACCESS_KEY` / `SECRET_KEY` environment variables. The old names still work until v3
  with a `DeprecationWarning`, and are read only when neither new name is set.
  Constructor arguments still win. Setting only one key now logs a warning.
- **Plain-HTTP HMAC warning.** A client with HMAC keys whose `url` or `stats_url` is
  `http://` to a non-loopback host logs one warning. Requests are still sent; switch to
  `https` or a private network, or filter the `swgoh_comlink._base` logger.
- **Optional response size limits.** New keyword-only `max_response_bytes` and
  `max_game_data_bytes` (for `/data`) arguments make the clients raise
  `SwgohComlinkValueError` for a larger response, instead of reading it all into
  memory. Both default to `None`, so nothing changes unless you set them. See
  [Limiting Response Size](api/comlink.md#limiting-response-size).
- **`SwgohComlinkAsync` closes idle connections after 5 s.** It no longer keeps idle
  pooled connections open forever; both clients now use the HTTP library's default pool
  limits. A new keyword-only `limits=` argument on both clients sets other limits, e.g.
  `limits=httpx2.Limits(keepalive_expiry=None)` restores the old async behaviour (v2.9
  took an `httpx.Limits`; see [section 11](#if-you-pass-limits)). Request timeouts are
  unchanged.
- **HTTP error messages are truncated.** `str(exc)` for `SwgohComlinkHTTPError` cuts a
  body longer than 512 characters and appends `… (N bytes total)`. Read the full body
  from `exc.response.text`; `exc.code`, `exc.detail` and the exception class still come
  from the full body.
- **Bad league or division names raise `SwgohComlinkValueError`.** `get_leaderboard`
  raised a bare `KeyError` for an unknown `league` or `division` name; it now raises
  `SwgohComlinkValueError` (a `ValueError`, not a `KeyError`) listing the valid names.
  Catch `SwgohComlinkValueError` instead of `KeyError`.
- **`StatCalc.set_game_data` validates its tables.** A missing `unitData`, `gearData`,
  `modSetData`, `crTables`, `gpTables` or `relicData` table, or one set to `None`, raises
  `SwgohComlinkValueError` naming it, instead of `KeyError` or `AssertionError`. The
  previously loaded data is kept.
- **StatCalc game data download is capped.** `StatCalc()` fetches through the HTTP
  library (in v2.9, `httpx` with the certifi CA bundle; from v2.10, `httpx2` with the
  [OS trust store](#tls-the-os-trust-store-replaces-certifi)) and follows redirects in both the sync
  and async paths. A body over 64 MiB raises `SwgohComlinkValueError`. New keyword-only
  `game_data_url` and `expected_sha256` on `StatCalc()` and `StatCalcAsync.create()` pick
  the source and verify its SHA-256; the default stays the latest `main` of
  swgoh-utils/gamedata.
- **`StatCalcAsync` can calculate off the event loop.** New `acalc_char_stats`,
  `acalc_ship_stats`, `acalc_roster_stats` and `acalc_player_stats` run the matching
  `calc_*` method in a worker thread. The sync `calc_*` methods are unchanged but block the
  loop; in async code, replace `calc.calc_player_stats(p)` with
  `await calc.acalc_player_stats(p)`.
- **StatCalc reads game data tables by `str` key.** `set_game_data` rebuilds any table
  holding non-`str` keys (such as `int` keys from a hand-built dict) with `str` keys, so
  it now gives the same results as JSON game data; your dict is not modified. Such a
  rebuilt table is a copy: call `set_game_data` again after changing it. The same applies
  to a unit's `skills` list, which `set_game_data` indexes by skill id, and to
  `gpTables["modRarityLevelTierGP"]`, which it indexes by pips, level and tier.
- **`DataItems.OVERCHARGE` and a wider `SEGMENT4` need Comlink 4.6.0 or later.** Game
  client 0.41 added the `Overcharge` bit (2<sup>52</sup>). `DataItems.OVERCHARGE` requests
  `overchargeDefinition`, `overchargeStatGroup` and `overchargePointMissionLookup` (each also
  available under its own alias, e.g. `DataItems.OVERCHARGE_STAT_GROUP`), and
  `Constants.get("Overcharge")` resolves it. The game folded the bit into segment 4, so
  `DataItems.SEGMENT4` / `Constants.Segment4` changes from `3377424842620928` to
  `7881024469991424`, and `items` accepts 1 to 2<sup>53</sup> − 1. A Comlink release
  older than 4.6.0 rejects both values with an HTTP 400.

## 11. v2.10: httpx2 replaces httpx

Upgrading from v2.9 to v2.10.

### What changed

Both clients and `StatCalc` now run on [httpx2](https://github.com/pydantic/httpx2),
Pydantic's maintained fork of `httpx`. It keeps the `httpx` API under a new import name.
`httpx2` replaces `httpx` and `certifi` as the package's only dependency, so a fresh
install no longer includes either of them.

The legacy `httpx` package still works until v3, as a deprecated fallback. See
[Staying on httpx for now](#staying-on-httpx-for-now).

### Do I need to do anything?

**Not for the move to `httpx2` if you only call client methods and catch `SwgohComlink*`
exceptions.** Requests, responses, retries and timeouts are unchanged. The other changes
of v2.10 are in [Upgrading to 2.10](#upgrading-to-210).

Read on if your code does any of the following:

- passes `limits=` to a client;
- uses `comlink.client` or `comlink.stats_client` directly, or inspects `exc.response`
  or `exc.__cause__`;
- configures the `httpx` or `httpcore` loggers;
- runs where the operating system has no CA certificates, such as some minimal
  container images.

`swgoh-migrate` flags most of these:

```bash
swgoh-migrate /path/to/your/project
```

### If you pass `limits=`

Build the limits from `httpx2`:

```diff
- import httpx
+ import httpx2

- comlink = SwgohComlink(limits=httpx.Limits(max_connections=100, max_keepalive_connections=20, keepalive_expiry=30))
+ comlink = SwgohComlink(limits=httpx2.Limits(max_connections=100, max_keepalive_connections=20, keepalive_expiry=30))
```

Give all three fields. A field you leave out means "no limit", not the default, in both packages:
`Limits(keepalive_expiry=30)` on its own also removes the caps on open and kept-alive connections.

An `httpx.Limits` still works until v3. It is converted to `httpx2.Limits` with a
`SwgohComlinkDeprecationWarning`, and `comlink.limits` holds the converted object.

### If you use the HTTP objects directly

Objects from the HTTP library now come from `httpx2`, and `httpx` types do not match
them in `isinstance` checks or `except` clauses:

| Where | v2.9 | v2.10 |
|---|---|---|
| `comlink.client`, `comlink.stats_client` | `httpx.Client` / `httpx.AsyncClient` | `httpx2.Client` / `httpx2.AsyncClient` |
| Transports or event hooks you add to them | `httpx.HTTPTransport`, … | `httpx2.HTTPTransport`, … |
| `SwgohComlinkHTTPError.response` | `httpx.Response` | `httpx2.Response` |
| `SwgohComlinkHTTPError.__cause__` | `httpx.HTTPStatusError` | `httpx2.HTTPStatusError` |
| `SwgohComlinkTransportError` for a network error: `__cause__` | `httpx.RequestError` | `httpx2.RequestError` |

```diff
- import httpx
+ import httpx2

  try:
      comlink.get_player(allycode=245866537)
  except SwgohComlinkHTTPError as e:
-     assert isinstance(e.response, httpx.Response)
+     assert isinstance(e.response, httpx2.Response)
```

Prefer the `SwgohComlink*` exceptions and their attributes (`status`, `code`, `detail`,
`retry_after`) where you can: they do not depend on the HTTP library.

### Logging

The HTTP library's loggers are renamed. Settings on the old names still work but no
longer affect anything, so the per-request `INFO` lines come back:

| v2.9 | v2.10 |
|---|---|
| `httpx` (one `HTTP Request: …` line per request at `INFO`) | `httpx2` |
| `httpcore`, `httpcore.connection`, `httpcore.http11` | `httpcore2`, `httpcore2.connection`, `httpcore2.http11` |

```diff
- logging.getLogger("httpx").setLevel(logging.WARNING)
+ logging.getLogger("httpx2").setLevel(logging.WARNING)
```

The default `User-Agent` header is now `python-httpx2/<version>`. HMAC signatures do
not cover it, so HMAC authentication is unaffected.

### TLS: the OS trust store replaces certifi

`httpx2` checks HTTPS certificates against the operating system's trust store instead of
the `certifi` bundle. This applies to the `StatCalc` game data download and to `https://`
comlink URLs:

- **macOS and Windows:** the system keychain or certificate store, through `truststore`.
- **Linux:** the system CA files, such as `/etc/ssl/certs/ca-certificates.crt` from the
  `ca-certificates` package.

Certificates your organisation installs in the OS, such as a corporate proxy's root CA,
are now trusted without extra configuration. Images without any CA certificates now fail
with `CERTIFICATE_VERIFY_FAILED`. `StatCalc` reports this as a `RuntimeError`, with the
TLS error in its cause chain. The official `python:*-slim` images include
`ca-certificates` and work unchanged. To fix an image without CA certificates, either
install `ca-certificates`, or point `SSL_CERT_FILE` at a CA bundle:

```bash
pip install certifi
export SSL_CERT_FILE="$(python -m certifi)"
```

`SSL_CERT_FILE` and `SSL_CERT_DIR` override the default on every OS. `verify_ssl=False`
still turns verification off.

### Staying on httpx for now

If you need time to migrate, install the deprecated `httpx` extra and select the legacy
package before `swgoh_comlink` is imported:

```bash
pip install "swgoh_comlink[httpx]"
export SWGOH_COMLINK_HTTP_BACKEND=httpx
```

- The package is chosen once, when `swgoh_comlink` is first imported. Setting the
  variable after that has no effect.
- The extra on its own does not switch packages: without the variable, `httpx2` is used.
- The legacy package is also used if `httpx2` cannot be imported at all.
- An empty value means the default. Any value other than `httpx` or `httpx2` raises
  `ImportError` on import.

On the legacy package, building a client and downloading `StatCalc` game data emit a
`SwgohComlinkDeprecationWarning` that points at your code. It is a `FutureWarning`, so
Python shows it by default. To hide it while you migrate:

```python
import warnings

from swgoh_comlink import SwgohComlinkDeprecationWarning

warnings.filterwarnings("ignore", category=SwgohComlinkDeprecationWarning)
```

In a test suite, filter it in your pytest settings instead:

```toml
[tool.pytest.ini_options]
filterwarnings = ["ignore::swgoh_comlink.SwgohComlinkDeprecationWarning"]
```

Python's own `-W` option and `PYTHONWARNINGS` cannot name this category, because they are
read before `swgoh_comlink` can be imported. v3 removes the extra, the variable and the
warning, and runs on `httpx2` only.

### Applications that call `httpx2.alias_httpx()`

`httpx2.alias_httpx()` makes `import httpx` return `httpx2` for the whole process.
`swgoh_comlink` detects this and treats it as `httpx2`, even when
`SWGOH_COMLINK_HTTP_BACKEND=httpx` is set, and it does not warn.

## Summary of changes

| Area | Before (v1.x) | After |
|------|---------------|-------|
| HTTP library | `requests` | `httpx` (v2.0–v2.9), `httpx2` (v2.10+) |
| Transport exception | `requests.RequestException` | `SwgohComlinkException` (wraps `httpx2.RequestError`) |
| Exception hierarchy | `SwgohComlinkException`, `SwgohComlinkValueError` | Added `SwgohComlinkTypeError` |
| `get_logger(log_level=)` | Accepted `log_level`, auto-configured handlers | No `log_level` param, no auto-configuration |
| Default log output | Console output at INFO level | Silent (NullHandler only) |
| Client lifecycle | No close needed | Use `with` or call `close()` |
| Async support | Not available | `SwgohComlinkAsync` |
| Local stat calc | Not available | `StatCalc` (sync) / `StatCalcAsync` (async) |
| `_request(url_base=)` | `url_base` parameter | `stats` bool + `timeout` |
| `helpers.py` | Single 1,970-line file | `helpers/` subpackage (all imports preserved) |
| All sentinels | Exported from helpers | Removed — use `None` or required positional args |
| `get_gac_brackets(limit=)` | Sentinel default | `int` default `0` (0 = no limit) |
| GAC bracket scanning | Linear O(n) | Exponential probe + binary search O(log n) |
| Migration checker | Not available | `swgoh-migrate` CLI / `python -m swgoh_comlink.migrate` |
| `DataItems.SEGMENT2` value | `68717379584` | `1125968624222208` (server-aligned) |
| `DataItems.SEGMENT4` value | `281200098803712` | `7881024469991424` (server-aligned) |
| `get_game_data(items=)` values | Any bitmask | Any bitmask from 1 to 2<sup>53</sup> − 1, or `-1` |

## 12. Typed responses

The release after v2.10 adds [typed responses](typed-responses.md). Nothing changes at runtime:
every method returns the same dictionary as before. What changes is how eleven methods are
annotated, from `dict[str, Any]` to the `TypedDict` of their response in `swgoh_comlink.wire`,
so a type checker can report code that passed before. They are `get_player()`,
`get_player_arena()`, `get_guild()`, `get_guilds_by_name()`, `get_guilds_by_criteria()`,
`get_leaderboard()`, `get_guild_leaderboard()`, `get_events()`, `get_game_metadata()`,
`get_game_data()` and `get_segmented_content()`.

| A type checker reports | Why | What to do |
|------------------------|-----|------------|
| A function of yours annotated `dict` or `dict[str, Any]` does not accept the value from one of those methods. | A `TypedDict` is not a `dict[str, Any]` to a type checker. | Annotate the parameter with the `wire` type, or with `collections.abc.Mapping[str, Any]` if the function only reads it. |
| A function of yours annotated `list[dict[str, Any]]` does not accept a list out of a response, such as `game_data["units"]`. | The list now holds `TypedDict`s. | Annotate the parameter with the `wire` type, such as `list[wire.UnitDef]`, or with `collections.abc.Sequence[Mapping[str, Any]]` if the function only reads it. |
| An assignment such as `player["myNote"] = ...` is an unknown key. | A `TypedDict` has only the keys Comlink sends. | Copy the response first: `plain: dict[str, Any] = dict(player)`. |
| `unit["stats"]` or `unit["gp"]` is an unknown key, on a unit you passed to the calculator. | The calculator adds those keys; Comlink's response does not have them. | Read them from the value the calculator returns: `calculated = calc.calc_char_stats(unit)`. |
| `guild["profile"]["name"]`: the object can be `None`. | Comlink sends `null` for a nested object that is not set. | Check it first: `profile = guild["profile"]`, then `profile["name"] if profile else ...`. |
| An override of `calc_player_stats()`, `calc_char_stats()`, `calc_ship_stats()`, `calc_char_gp()`, `calc_ship_gp()` or their `acalc_` counterparts is incompatible. | Those methods now also accept the `wire` types, so an override that takes only `dict[str, Any]` accepts less than the method it replaces. | Give the override the same parameter annotations as the method. |

Calls with `enums=True` are still annotated as plain dictionaries, and so is
`get_game_data(strip_empty=True)`. The other `get_` methods are annotated as before; see
[Which methods have typed responses](typed-responses.md#which-methods-have-typed-responses).

The library's own functions take the typed values without a cast: see
[If your type checker now reports errors](typed-responses.md#if-your-type-checker-now-reports-errors).
To find these reports in your own code, and the code a type checker does not reach until you
annotate it, see
[Checking your code with a type checker](typed-responses.md#checking-your-code-with-a-type-checker).

### Helper function parameters

The helper functions that read a response are annotated to accept the typed values. A
parameter that was `list[dict[str, Any]]` is now `Sequence[Mapping[str, Any]]`, and one that was
`dict[str, Any]` is now `Mapping[str, Any]`. Every call that type-checked before still does,
and at runtime the functions still require lists of dictionaries.

`get_playable_units()` and `get_current_datacron_sets()` return some of the records they are
given. They are now annotated as returning a list of the type they were given, so plain
dictionaries in give `list[dict[str, Any]]` out, as before.

### `_request()`, `_send()` and `_post()`

These only matter if you subclass a client and override them. Each gained a keyword-only
`decode` argument, the function that turns the response body into the value `decode_as` asked
for, and each is now annotated as returning `Any`:

```diff
  def _request(
      self,
      method: str = "POST",
      endpoint: str | None = None,
      payload: dict | list | None = None,
      stats: bool = False,
      timeout: float | None = None,
+     *,
+     decode: Callable[[bytes], Any] | None = None,
- ) -> dict | list:
+ ) -> Any:
```

An override must accept `decode` and pass it on. One that does not raises `TypeError`, because
the clients pass the argument even on a call that does not use `decode_as`.
