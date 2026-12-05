# Retries and Rate Limits

By default a client makes one attempt per call. If Comlink refuses it, the call raises
a [typed error](errors.md) and you decide what to do. A `RetryPolicy` passed as the
keyword-only `retry` argument makes the client do the obvious thing for you: wait and try
again when the refusal means the call was not carried out. This page explains when that
helps, what it never does, and how to set it up. The [`RetryPolicy`
reference](api/comlink.md#retries-and-pacing) lists every field.

```python
from swgoh_comlink import RetryPolicy, SwgohComlink

comlink = SwgohComlink(retry=RetryPolicy())
```

## What is retried

The client retries only failures that tell it the call was not carried out, so a retry
cannot do the work twice.

| Failure | Exception | Retried |
|---------|-----------|---------|
| HTTP 429, or the game's `Rate exceeded!` (sent as HTTP 502) | `SwgohComlinkRateLimitError` | Yes, unless `retry_rate_limited=False` |
| HTTP 503, Comlink busy or not ready | `SwgohComlinkUnavailableError` | Yes, unless `retry_unavailable=False` |
| Could not connect: refused, unknown host, connect timeout, no free pooled connection | `SwgohComlinkConnectionError` | Only with `retry_connect_errors=True` |

Everything else is raised at once:

- Any other 4xx status (`SwgohComlinkClientError`): the same request will be rejected
  again.
- Any other error status, such as a plain 500 or 502 (`SwgohComlinkHTTPError`).
- A timeout or broken connection after the request was sent (`SwgohComlinkTimeoutError`,
  `SwgohComlinkTransportError`). Comlink may already have acted on the request, so the
  client does not send it again. Retry these yourself only when repeating the call is
  harmless.
- A response that cannot be decoded, or that is over a size limit
  (`SwgohComlinkDecodeError`, `SwgohComlinkValueError`).

A failure to connect is the one network error that is safe to retry, because the service
never received the request. It is off by default; turn it on with `retry_connect_errors`.
It pairs well with a short connect timeout, so a service that is down is noticed in
seconds: see [Timeouts](configuration.md#timeouts).

## How long it waits

`attempts` is the total number of tries, the first included. The default is 5. Before each
retry the client waits, in this order of preference:

1. the response's `Retry-After` header, when it has one and `respect_retry_after` is on,
   capped at `max_retry_after` (60 s by default);
2. otherwise the next value of `backoff`: 5, 10, 20 and 40 seconds by default. The last
   value repeats if the schedule runs out, and an empty schedule retries at once.

The `Retry-After` header comes first for 429 and 503 alike, so the 5, 10, 20 and 40 second
schedule applies only to responses that carry no usable `Retry-After`.

A failure to connect has no `Retry-After`, so it always uses `backoff`.

On top of the wait, the client adds a random extra of up to `jitter` times the wait (20% by
default). Jitter only adds time: a retry never starts before the wait it was given.
Callers that were refused together do not all come back at the same moment. The cap bounds
the header's value; the jitter is added after it. Set `jitter=0` for exact waits.

With the defaults, a call that is refused every time makes five requests. If the responses
carry no `Retry-After`, it waits about 5, 10, 20 and 40 seconds between them. If each carries
a large one, each wait is the `max_retry_after` cap instead: up to 4 x 60 s = 240 s, 288 s with
jitter. When the last attempt fails, the exception from that attempt is raised.

## Pacing

Retrying reacts to a refusal. Pacing avoids one. The game refuses calls with
`Rate exceeded!` at roughly 15 calls a second to one endpoint, and a burst such
as fetching every member of a guild can reach that.

`min_interval` is the minimum number of seconds between the starts of two calls to the
same endpoint on one client. It counts across threads, or across tasks on the async client,
and calls that are due are served in the order they asked. `0.4` keeps a burst well under
the game's limit. Different endpoints are paced separately, so a `get_guild()` call does
not wait for a `get_player()` call.

`unpaced_endpoints` lists endpoints that are never paced or held back, by name:
`"player"`, `"guild"`, `"metadata"`, `"data"`, `"localization"`, `"getGuilds"`,
`"getLeaderboard"`, `"getEvents"`, `"enums"`, and so on. The name is the last part of the
URL path the client calls, and `"api"` stands for every call to the swgoh-stats service.
Pacing applies even with `attempts=1`.

```python
RetryPolicy(min_interval=0.4, unpaced_endpoints=frozenset({"metadata"}))
```

### A refusal holds the endpoint

When a call is refused for rate limiting and will be retried, the client holds back the
endpoint it came from for the length of the retry wait. During the hold no call to that
endpoint starts on the client, whether it is a retry or a new call. Callers back off
together instead of piling more refused calls on the game. The hold is per client: another
client, or another process, does not see it. An endpoint in `unpaced_endpoints` is never
held, and the refused call waits alone.

A failure to connect and an HTTP 503 are waited out by the failed call alone and do not
hold the endpoint.

On the async client the waits use `asyncio.sleep` and do not block the event loop. A task
that is cancelled while it waits gives its place back, so cancelling a batch does not delay
the calls after it.

## A starting policy for a bot

A bot that reads a guild's members fetches one profile per player, often all at once. This
policy paces the burst, retries refusals and short outages, and fails quickly when the
service is not there:

```python
import asyncio

import httpx2

from swgoh_comlink import RetryPolicy, SwgohComlinkAsync, SwgohComlinkException

policy = RetryPolicy(attempts=5, min_interval=0.4, retry_connect_errors=True)


async def fetch_guild_players(allycode: int) -> list[dict]:
    async with SwgohComlinkAsync(
        retry=policy,
        timeout=httpx2.Timeout(60, connect=5),
    ) as comlink:
        player = await comlink.get_player(allycode=allycode)
        guild = await comlink.get_guild(guild_id=player["guildId"])
        return await asyncio.gather(*(comlink.get_player(player_id=member["playerId"]) for member in guild["member"]))


try:
    players = asyncio.run(fetch_guild_players(245866537))
except SwgohComlinkException as exc:
    print(f"Could not fetch the guild: {exc}")
```

What each setting is for:

- `min_interval=0.4` spaces the `get_player()` calls 0.4 seconds apart, so a 50-member guild
  takes about 20 seconds and stays clear of the game's limit. If you measure that Comlink
  accepts a faster rate for you, lower it.
- The default `backoff` and `attempts=5` ride out a rate refusal that slips through, and a
  Comlink that is restarting (HTTP 503 or a refused connection). Without `Retry-After`
  headers the worst case for one call is about 75 seconds of waiting, up to 90 with jitter.
  If Comlink answers each refusal with a large `Retry-After`, it is up to 240 seconds, 288
  with jitter.
- `connect=5` makes an unreachable service fail in 5 seconds per attempt. The read timeout
  of 60 seconds is generous for one profile.

These values are a starting point. Raise `attempts` or `backoff` for a service that is
often busy, and lower the read timeout if your bot must answer quickly.

When the policy gives up, the last attempt's exception is raised. Catch it as described in
[Errors](errors.md).

## Health probes

`get_livez()` and `get_readyz()` make a single attempt and are never retried or paced,
whatever the client's policy. They exist to answer "is it up right now?", so a service that
is starting raises `SwgohComlinkUnavailableError` at once instead of waiting through a
backoff schedule. Both return the decoded JSON body, `{"status": "ok"}` when healthy.

```python
from swgoh_comlink import SwgohComlink, SwgohComlinkException

with SwgohComlink() as comlink:
    try:
        comlink.get_readyz()
    except SwgohComlinkException:
        print("Comlink is not ready yet")
```

## Logging

The client logs each retry at `INFO` on the `swgoh_comlink` loggers, naming the exception,
the endpoint, the attempt and the wait, and `Pacing <endpoint> for <n>s` at `DEBUG`. See
[Logging](logging.md) for how to show them.
