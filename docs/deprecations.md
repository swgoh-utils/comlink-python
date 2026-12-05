# Deprecations

Everything on this page still works in v2.10 and is removed in v3. The table says which
items emit a `SwgohComlinkDeprecationWarning` when your code uses them, and which
[`swgoh-migrate`](#finding-them-with-swgoh-migrate) rule finds them ahead of time, with the
rule's severity. The warnings for `get_name_spaces()` and for an unrecognised `items` name
arrive with the 2.10 release.

## What is deprecated

| Deprecated | Use instead | Warns when used | `swgoh-migrate` rule |
|------------|-------------|-----------------|----------------------|
| `getEnums()` | `get_enums()` | Yes | DEP050 (WARNING) |
| `getEvents()` | `get_events()` | Yes | DEP050 (WARNING) |
| `getGameData()` | `get_game_data()` | Yes | DEP050 (WARNING) |
| `getLocalization()` | `get_localization()` | Yes | DEP050 (WARNING) |
| `getLocalizationBundle()` | `get_localization()` | Yes | DEP050 (WARNING) |
| `getGameMetaData()` | `get_game_metadata()` | Yes | DEP050 (WARNING) |
| `getMetaData()` | `get_game_metadata()` | Yes | DEP050 (WARNING) |
| `getPlayer()` | `get_player()` | Yes | DEP050 (WARNING) |
| `getPlayerArena()` | `get_player_arena()` | Yes | DEP050 (WARNING) |
| `getPlayerArenaProfile()` | `get_player_arena()` | Yes | DEP050 (WARNING) |
| `getGuild()` | `get_guild()` | Yes | DEP050 (WARNING) |
| `getGuildByName()` | `get_guilds_by_name()` | Yes | DEP050 (WARNING) |
| `getGuildByCriteria()` | `get_guilds_by_criteria()` | Yes | DEP050 (WARNING) |
| `getLeaderboard()` | `get_leaderboard()` | Yes | DEP050 (WARNING) |
| `getGacLeaderboard()` | `get_leaderboard()` | Yes | DEP050 (WARNING) |
| `getGuildLeaderboard()` | `get_guild_leaderboard()` | Yes | DEP050 (WARNING) |
| `getVersion()` | `get_latest_game_data_version()` | Yes | DEP050 (WARNING) |
| `get_player_arena(playerDetailsOnly=...)` | `get_player_arena(player_details_only=...)` | Yes | DEP051 (WARNING) |
| `get_guild(includeRecent=...)` | `get_guild(include_recent_guild_activity_info=...)` | Yes | DEP051 (WARNING) |
| The legacy `httpx` package: `SWGOH_COMLINK_HTTP_BACKEND=httpx` and the `[httpx]` extra | `httpx2`, the default dependency; unset the variable | Yes, when a client is built | DEP040 (INFO), DEP041 (WARNING): code that imports or uses `httpx` next to `swgoh_comlink` |
| Passing an `httpx.Limits` as `limits=` | `httpx2.Limits` | Yes | DEP041 (WARNING) |
| The `ACCESS_KEY` and `SECRET_KEY` environment variables | `COMLINK_ACCESS_KEY` and `COMLINK_SECRET_KEY` | Yes, when a client reads them | DEP060 (WARNING): code that reads them |
| `get_name_spaces()` | Nothing: the route has been removed from the Comlink service. Remove the call. | Yes, from the 2.10 release | DEP052 (WARNING) |
| An `items` name that `get_game_data()` does not recognise | A `DataItems` member, a name `Constants.get()` resolves, or a number | Yes, from the 2.10 release | None |

The camelCase methods take exactly the same arguments as their replacements and return
the same results. The snake_case spellings `get_localization_bundle()`, `get_metadata()`,
`get_arena()`, `get_player_arena_profile()` and `get_gac_leaderboard()` are not
deprecated.

An `items` name that `get_game_data()` does not recognise fetches every collection and
warns in v2.10; in v3 it raises. Check the spelling against `DataItems`.

The `ACCESS_KEY` and `SECRET_KEY` variables are read only when neither namespaced
variable is set. Rename them where they are set, in your shell profile, `.env` file,
container or CI settings; `swgoh-migrate` only finds Python code that reads them.

## Seeing the warnings

`SwgohComlinkDeprecationWarning` is a `FutureWarning`, so Python shows it by default,
pointing at the line of your code that used the deprecated spelling. For a coroutine
method of `SwgohComlinkAsync`, that is the line that calls it, even when the coroutine is
awaited elsewhere, for example through `asyncio.gather()`.

!!! note "Changed in v2.10"
    The `ACCESS_KEY` / `SECRET_KEY` warning used to be a plain `DeprecationWarning`, which
    Python hides by default outside `__main__`. It is now a
    `SwgohComlinkDeprecationWarning` like the others, so a filter on `DeprecationWarning`
    no longer matches it.

To turn the warnings into errors in a test suite, so that nothing deprecated creeps back
in, add a filter to your pytest settings:

```toml
[tool.pytest.ini_options]
filterwarnings = ["error::swgoh_comlink.SwgohComlinkDeprecationWarning"]
```

Outside pytest, do the same in code, after `swgoh_comlink` is imported:

```python
import warnings

from swgoh_comlink import SwgohComlinkDeprecationWarning

warnings.simplefilter("error", SwgohComlinkDeprecationWarning)
```

To hide them while you migrate, use `"ignore"` in place of `"error"`. Python's own `-W`
option and `PYTHONWARNINGS` cannot name this category, because they are read before
`swgoh_comlink` can be imported.

## Finding them with `swgoh-migrate`

`swgoh-migrate` (also `python -m swgoh_comlink.migrate`) scans your code without running
it. `--list-rules` lists every rule with its severity.

```bash
swgoh-migrate /path/to/your/project
```

To make a CI job fail while deprecated spellings remain, raise the exit threshold with
`--fail-on`. Each rule has its own severity, shown in the table above and by
`--list-rules`: with `--fail-on WARNING`, every rule on this page fails the run except
DEP040, which is INFO. By default only ERROR findings fail it.

```bash
swgoh-migrate . --fail-on WARNING
```

| Exit status | Meaning |
|-------------|---------|
| `0` | No reported finding is at or above the `--fail-on` severity (default `ERROR`). |
| `1` | A reported finding is at or above the `--fail-on` severity, or the path does not exist. |
| `2` | The command line is invalid. |

Other options that help in CI:

- `--format json` prints only a JSON array of findings on stdout, each with the fields
  `file`, `line`, `rule_id`, `severity`, `message`, `suggestion` and `line_text`.
- `--ignore DEP030,DEP012` skips rules everywhere. It can be given more than once.
- A comment such as `# swgoh-migrate: ignore[DEP050]` skips those rules for one
  statement. It may go on any line of a statement that spans several lines, such as after
  the closing bracket. Separate several ids with commas.
- Findings that `--severity` or `--ignore` hide never fail the run.

The checker reads code, not comments or strings, so a commented-out call or an example in
a docstring is not reported. Its limits:

- It cannot tell which object a method belongs to: a `getPlayer()` method of an unrelated
  class is reported too. Mark such a line with an ignore comment.
- Rules about `swgoh_comlink`'s own names, such as DEP010 (`Constants.<legacy name>`) and
  the `httpx` rules, check only files that import `swgoh_comlink`. A file that gets
  `Constants` through a re-export, such as `from mypkg.shim import Constants`, and never
  imports `swgoh_comlink` itself is not checked by them.
- Inside an f-string, Python 3.12 and later tokenise the replacement fields as code, so
  `f"{client.getPlayer(1)}"` is reported there. Python 3.11 reads the whole f-string as one
  string, and does not report it.
