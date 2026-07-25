# kimetsu

Typed Python client for the Kimetsu remote brain.

## What it is

A sync + async client over the Kimetsu remote brain's MCP JSON-RPC endpoint.
Requires a running `kimetsu-remote` server; you supply its base URL, a bearer
token, and the repo name.

## Install

```
pip install kimetsu
```

## Quickstart (sync)

```python
from kimetsu import KimetsuClient

client = KimetsuClient(base_url="https://brain.example.com", token="tok_...", repo="web")
client.record("Use `just migrate`, never raw sqlx", tags=["db", "workflow"])
ctx = client.context("how do we run migrations?", tags=["db"])
print(ctx.capsules)
```

## Quickstart (async)

```python
import asyncio
from kimetsu import AsyncKimetsuClient

async def main():
    async with AsyncKimetsuClient(base_url="https://brain.example.com", token="tok_...", repo="web") as client:
        ctx = await client.context("how do we run migrations?", tags=["db"])
        print(ctx.capsules)

asyncio.run(main())
```

## Configuration / env vars

`KIMETSU_REMOTE_URL`, `KIMETSU_REMOTE_TOKEN`, `KIMETSU_REMOTE_REPO` (used when
the matching constructor arg is omitted). Optional `timeout` (default 30s).

## API surface — method → remote tool

| SDK call | Remote tool |
| --- | --- |
| `context` | `kimetsu_brain_context` |
| `record` | `kimetsu_brain_record` |
| `status` | `kimetsu_brain_status` |
| `insights` | `kimetsu_brain_insights` |
| `cite` | `kimetsu_brain_cite` (record that a memory materially helped) |
| `call` | any tool by name — see below |
| `memory.search` | `kimetsu_brain_memory_search` |
| `memory.add` | `kimetsu_brain_memory_add` |
| `memory.list` | `kimetsu_brain_memory_list` |
| `memory.top` | `kimetsu_brain_memory_top` |
| `memory.accept` | `kimetsu_brain_memory_accept` |
| `memory.reject` | `kimetsu_brain_memory_reject` |
| `memory.invalidate` | `kimetsu_brain_memory_invalidate` |
| `memory.blame` | `kimetsu_brain_memory_blame` (per-run citation attribution — pass a `run_id`, returns which memories that run cited) |
| `memory.proposals` | `kimetsu_brain_memory_proposals` |
| `memory.conflicts` | `kimetsu_brain_memory_conflicts` |
| `memory.conflict_resolve` | `kimetsu_brain_conflict_resolve` |
| `memory.prune` | `kimetsu_brain_prune` |
| `config.show` | `kimetsu_brain_config_show` |
| `models.list` | `kimetsu_brain_model_list` |
| `benchmark.context` | `kimetsu_benchmark_context` |
| `benchmark.record_outcome` | `kimetsu_benchmark_record_outcome` |

(`AsyncKimetsuClient` mirrors every method with `await`.)

Required arguments: `record` requires `tags`, `memory.add` requires `scope`,
and `benchmark.record_outcome` requires `task` — all three raise `TypeError`
if omitted, e.g. `client.benchmark.record_outcome(task="my-task", passed=True)`.

`cite` is worth calling. Citations are the signal the brain's ranking actually
learns from — usefulness decay, the trust module's corroboration rule (which
erases an imported memory's origin discount once it has proven itself here), and
skill graduation all key off them. A client that never cites leaves the brain
unable to tell what worked from what merely got retrieved.

`call` reaches any tool by name, including ones newer than this package. The
brain grows tools faster than an SDK is republished, and a client with no escape
hatch sends its users back to shelling out.

## Errors

All error types are exported from the top level: `from kimetsu import KimetsuAuthError`.

`KimetsuError` (base), `KimetsuAuthError` (401/403), `KimetsuRateLimitError`
(429, `.retry_after`), `KimetsuToolError` (JSON-RPC tool error, `.code`),
`KimetsuProtocolError` (handshake/malformed envelope).

## Typed returns

`context`→`Context`, `status`→`Status` (`.initialized`, `.accepted`),
`memory.add`→`Memory` (`.id`, `.text`, `.tags`). Other methods return `dict`.
Every model allows extra fields, so anything the brain returns is reachable
whether or not this package knows about it yet.

### Reading a `Context` before you trust it

A bundle that answers the question and one that touches half of it look
identical from `.capsules` alone. Three fields tell them apart:

```python
bundle = client.context("how do we do a kubernetes rollout")

if bundle.skipped:
    ...  # nothing relevant at all; zero tokens were spent saying so
elif bundle.partial_evidence_notice:
    # A sentence written for a reader, naming what none of the capsules mention.
    print(bundle.partial_evidence_notice)
elif (bundle.evidence_coverage or 1.0) < 0.5:
    ...  # memory has part of this and knows it — prefer abstaining to inferring
```

`bundle.uncovered_terms` is the machine-readable half of the same signal.

When the question asked about order, `bundle.chronological` is true: the
capsules are oldest-first and each carries the date it was recorded.
`bundle.warm_start` is present only on a session's first call, and only from a
host with no session-start hook of its own.

## License

MIT OR Apache-2.0.

## Links

Main project: https://github.com/RodCor/kimetsu
