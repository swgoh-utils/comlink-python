# Why Switch to Typed Responses?

You do not have to. Every method still returns the dictionary it always has, and code written
against it keeps working. Typed responses are worth switching to for three reasons:

- A type checker and your editor find wrong keys, missing `None` checks and string-for-number
  mistakes before the code runs.
- A large response decodes in a fraction of the time and memory.
- A response that is not what you expected fails at the call, with the place named.

This page gives the evidence for each, then what switching costs. It applies to every client
method that has a typed response, not only to players and guilds. For how to use them, see
[Typed Responses](typed-responses.md).

## Which methods, and what you would switch to

| Methods | A typed dictionary | A model or your own type |
|---------|--------------------|--------------------------|
| `get_player()`, `get_player_arena()`, `get_guild()`, `get_guilds_by_name()`, `get_guilds_by_criteria()`, `get_leaderboard()`, `get_guild_leaderboard()`, `get_events()`, `get_game_metadata()`, `get_game_data()`, `get_segmented_content()` | Returned already, with nothing to pass | `decode_as=` |
| `get_localization()`, `get_enums()`, `get_unit_stats()` | No class; name the shape yourself, such as `decode_as=dict[str, str]` | `decode_as=` with your own type |
| `get_name_spaces()`, `get_livez()`, `get_readyz()`, `get_latest_game_data_version()` | None | None |

The eleven methods in the first row each have a response class. It exists twice under one
name: as a `TypedDict` in `swgoh_comlink.wire` and as a model in `swgoh_comlink.models`.
[Which methods have typed responses](typed-responses.md#which-methods-have-typed-responses)
gives the class for each.

For any of those eleven there are three options, and they can be mixed call by call:

| Option | You pass | You read | Needs |
|--------|----------|----------|-------|
| A typed dictionary | Nothing | `events["gameEvent"]` | Nothing |
| A generated model | The `models` class: `decode_as=models.Events` | `events.game_event` | The `msgspec` extra |
| Your own type | `decode_as=YourType` | The fields you declared | The `msgspec` extra |

The first option is not a switch at all. Upgrading the library gives it to you.

## Mistakes are found before the code runs

This code has three mistakes:

```python
from swgoh_comlink import SwgohComlink

with SwgohComlink() as comlink:
    player = comlink.get_player(allycode=245866537)
    guild = comlink.get_guild(player["guildId"], include_recent_guild_activity_info=True)

units = player["rosterUnits"]
first_relic = player["rosterUnit"][0]["relic"]["currentTier"]
strong = [member for member in guild["member"] if member["galacticPower"] > 5_000_000]
```

With an untyped dictionary, each one shows up only when its line runs, after the requests have
been made. The second is worse: it works when the first unit is a character and fails when it
is a ship, because Comlink sends `null` for a ship's `relic`.

With typed dictionaries a type checker reports all three without running anything. This is
ty's output:

```text
report.py:7:16: error[invalid-typed-dict-key] Unknown key "rosterUnits" for TypedDict `PlayerProfile` - did you mean "rosterUnit"?
report.py:8:15: error[not-subscriptable] Cannot subscript object of type `None` with no `__getitem__` method
report.py:9:51: error[unsupported-operator] Operator `>` is not supported between objects of type `str` and `Literal[5000000]`
```

The third is one that the response's own shape causes. Comlink sends 64-bit integers such as
`galacticPower` and `allyCode` as JSON strings. The types say `str`, so the checker tells you
where `int()` is missing.

Every method with a response class is checked the same way, whether you read its result as
a dictionary or as a model:

```python
from swgoh_comlink import SwgohComlink, models

with SwgohComlink() as comlink:
    events = comlink.get_events()
    typed = comlink.get_events(decode_as=models.Events)

ids = [event["ids"] for event in events["gameEvent"]]
names = [event.name_keys for event in typed.game_event]
```

```text
report.py:7:14: error[invalid-typed-dict-key] Unknown key "ids" for TypedDict `GameEvent` - did you mean "id"?
report.py:8:10: error[missing-attribute] Object of type `GameEvent` has no attribute `name_keys`
```

An editor that reads the same types completes key and attribute names as you type and shows
the type of each value. The [Models API](api/models.md) lists all 334 classes, so finding a
key in any response no longer means printing it and reading through it.

## Large responses take less time and memory

`decode_as` builds its result straight from the response bytes. A generated model is quicker
to build than a dictionary and holds less. A type of your own that declares only the fields
you read skips everything else in the response without building it.

This holds for every method, and matters more the larger the response is. Game data is the
largest by far. Measured on one machine with Python 3.14 and msgspec 0.23, on recorded
responses. The figures leave out the network:

| Decoding into | Player, 3.7 MB: time | Memory held | Game data, 394 MB: time | Memory held |
|---------------|----------------------|-------------|-------------------------|-------------|
| A dictionary (the default) | 15 ms | 16 MB | 1.9 s | 1,110 MB |
| The generated model | 5 ms | 12 MB | 0.65 s | 760 MB |
| A type declaring two fields | 2 ms | under 0.1 MB | 0.2 s | 2 MB |

Building the game data dictionary also needs 1.5 GB at its peak, about 400 MB more than it
holds afterwards. The other two rows have no such peak.

The difference is larger on Python 3.11, where the dictionary takes 7.3 s and the generated
model 3.0 s; see [How much faster](typed-responses.md#how-much-faster).

For the async client the decode time is also time the event loop is stopped, because the
response is decoded in the loop's thread. A type with a few fields cuts that from about 2
seconds to 0.2 for a full game data response. See
[JSON decoding and the event loop](game-data.md#json-decoding-and-the-event-loop).

## A wrong response fails at the call

A dictionary accepts whatever arrives. If a value is not what your code expects, the failure
comes later, somewhere in your code, as a `KeyError` or a `TypeError` that does not mention
the response.

With `decode_as`, the call itself raises `SwgohComlinkDecodeError`, and the message names the
type and the place:

```text
The service response could not be decoded as PlayerProfile: Expected `int`, got `str` - at `$.rosterUnit[0].currentRarity`
```

A generated model is also steadier than a dictionary when Comlink's responses change:

- A key the response leaves out becomes a default (`""`, `0`, `False`, `[]` or `None`)
  instead of a `KeyError`.
- A key a later Comlink adds is ignored instead of being a surprise.

## What it costs

**Typed dictionaries can make a type checker report code that passed before.** This applies
to the eleven methods, whose return annotations changed. Nothing changes at runtime. A
function of yours annotated `dict[str, Any]` does not accept the typed value, one annotated
`list[dict[str, Any]]` does not accept a list out of it, and reading into a nested object
needs a `None` check first. The library's own helpers and `StatCalc` accept the typed values.
The [Migration Guide](migration.md#12-typed-responses) lists each report and its fix.

**`decode_as` needs msgspec.** It is an optional dependency, installed with
`swgoh_comlink[msgspec]`. Calls without `decode_as` never import it.

**A model is not a dictionary.** `StatCalc` and the helper functions take the dictionaries,
not the models. Given a model, they raise `SwgohComlinkTypeError` with a message that names
the argument and says what to do. Convert first with `msgspec.to_builtins()`. For a recorded
player with 386 units, that gave the same stats and galactic power as the dictionary Comlink
sent:

```python
import msgspec

from swgoh_comlink import StatCalc, SwgohComlink, models

calc = StatCalc()

with SwgohComlink() as comlink:
    player = comlink.get_player(allycode=245866537, decode_as=models.PlayerProfile)

calculated = calc.calc_player_stats(msgspec.to_builtins(player))
```

If most of what you do with a response is pass it to `StatCalc`, keep the dictionary. It is
already typed.

**A model cannot tell you a key was missing.** A key the response left out and a key sent
with its default value look the same. The dictionary keeps that difference.

**Decoding is strict.** One value of the wrong type fails the whole call, where the dictionary
would have given you the rest. The generated classes were checked against a running Comlink
for all eleven methods, so this should only happen if Comlink's responses change. The one gap
is `get_segmented_content()`, which returned nothing to check against.

**Some calls work differently with `decode_as`:**

- `enums=True` responses do not fit the generated classes, which describe enums as numbers.
- `get_game_data()` does not accept `strip_empty=True` with it.
- `get_game_metadata()` and `get_enums()` skip the client's caches.

[What `decode_as` changes about a call](typed-responses.md#what-decode_as-changes-about-a-call)
has the details.

## Which to choose

| Your situation | Use |
|----------------|-----|
| A script that works, and no type checker | The dictionary. There is nothing to do. |
| You use a type checker or an editor with completion | The typed dictionaries the eleven methods already return |
| You would rather read attributes than keys, or want a wrong response to fail at the call | `decode_as` with the generated model |
| You read a few fields out of a large response | `decode_as` with your own type |
| You fetch game data in an async application | `decode_as` with your own type, to keep the event loop free |
| You pass a player to `StatCalc`, or game data to a helper | The dictionary |
| You store or compare responses exactly as Comlink sent them | The dictionary |
| You call with `enums=True` | The dictionary, or your own type declaring those fields as `str` |

## Switching one call at a time

There is no need to convert a whole program. Each call chooses for itself, so start with the
one that gains the most:

1. Upgrade, run your type checker, and fix what it reports about the results of the eleven
   methods. This step needs no new dependency.
   [Checking your code with a type checker](typed-responses.md#checking-your-code-with-a-type-checker)
   shows the command, and which code stays unchecked until you annotate it.
2. Install `swgoh_comlink[msgspec]`.
3. Pick one call to any method that has a response class. Pass `decode_as` and change the
   code that reads its result from keys to attributes.

    ```diff
    - from swgoh_comlink import SwgohComlink
    + from swgoh_comlink import SwgohComlink, models

      with SwgohComlink() as comlink:
    -     events = comlink.get_events()
    +     events = comlink.get_events(decode_as=models.Events)
    -     player = comlink.get_player(allycode=245866537)
    +     player = comlink.get_player(allycode=245866537, decode_as=models.PlayerProfile)

    - event_ids = [event["id"] for event in events["gameEvent"]]
    + event_ids = [event.id for event in events.game_event]
    - relics = [unit["relic"]["currentTier"] for unit in player["rosterUnit"] if unit["relic"]]
    + relics = [unit.relic.current_tier for unit in player.roster_unit if unit.relic]
    ```

4. For game data and other large responses, declare a type with only the fields you read.
   [`decode_as` with your own type](typed-responses.md#decode_as-with-your-own-type) shows how.
