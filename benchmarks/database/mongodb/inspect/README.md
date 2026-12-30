# Inspect the MongoDB benchmark replica

Run this Blood 0.0.24 tool on a trusted local host against a dedicated MongoDB 8.0 benchmark replica after recovery. Install the [MongoDB C Driver 2.x libraries](../README.md) including `libmongoc2` and `libbson2`. Expose private library directories via `LIBRARY_PATH`, `LD_LIBRARY_PATH` and `LD_RUN_PATH` if needed.

```sh
blood check --frozen
blood lint --frozen
blood test --frozen
blood test --frozen --engine native
mkdir -p /tmp/benchmark-tools
blood build mongo_inspect.main --release --frozen -o /tmp/benchmark-tools/inspect
/tmp/benchmark-tools/inspect "$PORT" coven
```

Set `PORT` to the numeric loopback port of the recovered trial. The application argument fixes the target database.

| Argument | Database |
| --- | --- |
| `nightwire` | `nightwire_benchmark` |
| `coven` | `coven_benchmark` |
| `fangmates` | `fangmates_bench` |

A successful command prints one JSON line. `version` comes from the running server. `settings` requires a writable primary in the local `vamp_preflight` configuration, persistent WiredTiger with snapshot support, a positive log sync counter and journaled majority acknowledgement by default. `catalog` records the database, collections and each observed index, including ordered key directions and uniqueness. Compare these definitions with the pinned application schema. Missing required collections, unfinished result cursors and unsupported index options cause the command to fail.

The inspector sends `hello`, `serverStatus`, `replSetGetConfig`, `listCollections` and `listIndexes`. It reads no application documents. It emits no raw diagnostic replies. A nonzero exit leaves the trial unverified. Journal activity proves only that the server has synced its log. Check the application’s actual client settings and reconcile its acknowledged actions after restart separately. A memory-backed replica is unsuitable for verifying storage across host failure.
