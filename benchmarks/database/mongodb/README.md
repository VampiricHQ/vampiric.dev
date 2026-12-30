# MongoDB document preflight

This Blood 0.0.24 workspace checks the MongoDB connector prerequisites for [A06](https://github.com/maplepreneur/hemocortex/blob/main/roadmap/05-applications.md). The [native test](preflight_tests.blood) drives the database directly with fictional records from [F03](https://github.com/maplepreneur/hemocortex/blob/main/spec/workloads.md). It collects no timing results.

## Reproduce the checks

Use a 64-bit installation of the MongoDB C Driver 2.x with the `mongoc2` and `bson2` development and runtime libraries. The local validation used version 2.5.5 on Linux. Libraries must be visible to both the linker and test executables. With a private library directory, include it in `LIBRARY_PATH`, `LD_LIBRARY_PATH` and `LD_RUN_PATH` before building.

From this directory, run the offline checks with `VAMP_TEST_MONGO_PORT` unset.

```sh
blood check --frozen
blood lint --frozen
blood test --frozen
blood test --frozen --engine native
(
  cd replica
  blood check --frozen
  blood lint --frozen
  blood test --frozen
  blood test --frozen --engine native
)
```

The main workspace passes four offline tests and skips one live test. The [replica launcher](replica/main.blood) has one separate offline test. To exercise the database, make the `mongo:8.0` image available to a local Docker daemon, then run the following from this directory.

```sh
(cd replica && blood run replica.main --frozen)
```

A successful live run reports **5 passed, 0 failed, 0 skipped**. The Blood launcher creates a new disposable container, discovers its ephemeral IPv4 loopback port and initializes a single-member replica set named `vamp_preflight`. Both database directories use private tmpfs mounts. No host directory, existing database, password or caller-provided MongoDB endpoint is needed. The runner sets `VAMP_TEST_MONGO_PORT` only on the test subprocess, disables Blood's test verdict cache, runs native tests and stops its own container after the tests return, including on failure. Docker removes that container on stop. Never set this variable to an existing database.

## Connection and durability checks

The test opens a randomly named database. Before creating the fixture it reads the driver's primary description, read and write concerns, and retryable-write flag. It checks the following effective values.

| Setting | Required value |
| --- | --- |
| Topology | One primary in `vamp_preflight`, advertising `127.0.0.1:27017` inside the container |
| Maximum wire version | 25, MongoDB 8.0 |
| Connection | Direct to the mapped loopback port, with the replica set name specified |
| Reads | Majority outside transactions and snapshot inside |
| Writes and transaction commits | `w=majority` and `journal=true` |
| Retryable writes | Disabled |
| Selection and socket timeouts | 5 seconds each |

The test refuses a transaction with journaling disabled and then checks out the only client again. With one replica, majority means the one local member. Reopening here creates a new driver pool against the same running database. This setup provides no evidence for power-loss recovery, failover or persistence after container removal.

## Operations under test

- **Nightwire** pages two tied stories by descending score and ascending ID, then stores one keyed vote, score increment and event in one transaction. Repeated requests leave the score at one. A unique-index failure after an increment, a local validation error after a delete and an explicit two-document rollback all leave the committed result intact.
- **Coven** uses indexed, canonical friendship pairs. Accepting a pending invitation updates post visibility and adds one event. A rolled-back removal restores access. Committing the removal hides the post from Sol in both the feed and direct query. Mira and Ren retain access. Replaying the removal adds no event.
- **Fangmates** holds two different clients at a barrier. Each issues a guarded update pipeline that records its own like and derives the match from the other like. Replays leave one pair and one match event. Both members read the same message after a repeated send. An outsider cannot read the conversation or append a message.
- A fresh pool checks saved state for all three fixtures, including the event records, exact message text and unique pair.

These are small document fixtures. Readers are materialized on one post and the example conversation fits in one document. The event assertions cover stored records. Full app adapters, browser requests, restart and missing-reply reconciliation, notification delivery and scored resource accounting remain outside this preflight. Any later comparison must include client and pool setup costs.

## Connector API

Call `vamp_mongodb.initialize()` once inside the native provider before starting workers. Shut down once after all workers and pools exit. Install `Pooled(uri, database, size)` at process scope. The shared pool permits 1–64 clients and returns `.Busy` immediately when full. Install a task-local `Checkout(false)` for ordinary work or `Checkout(true)` for a transaction. End the checkout before leaving the pool scope.

- `Session.info()` returns the replica description and effective client settings. Transactions require a replica set, majority reads, journaled majority writes and disabled retryable writes.
- `Session.get`, `insert`, `put` and `delete` use exact string keys. Insert requires a new key. Put replaces or upserts. Record bodies are stored under `value`.
- `Session.index` accepts ordered fields relative to `value` and a uniqueness flag. Install indexes outside transactions. `Session.find` accepts a structured filter over the complete document, ordered fields, offset and limit. Offsets are bounded at one million, limits at 1–100 and returned values at 8 MiB per page.
- `Session.update_one` combines the exact ID with an application-defined guard and runs a native update or pipeline. A false guard is a successful no-op. Read the resulting state to verify the effect. Keep every filter and mutation shape under application control.
- A failed operation prevents a partial commit. `Session.rollback()` aborts explicitly, and leaving a transaction uncommitted aborts it automatically. Both paths return the client. A failed native commit reports `.UnknownCommit`. Reconcile authoritative state before deciding whether to retry.

[The vendored connector](vendor/vamp_mongodb/) is a local development snapshot based on [vamp_mongodb at c801b33](https://github.com/maplepreneur/vamp_mongodb/tree/c801b33f83976750aae8f481f3aa3d0230aac064), under the [original license](vendor/vamp_mongodb/LICENSE). That published revision provides exact-ID methods. The snapshot adds ordered queries, indexes, guarded native updates, a bounded pool and multi-document transactions. Replace the snapshot with a pinned published dependency once the connector ships these APIs.

Only the connector has native symbols in the probe workspace. The separate replica launcher has a small FFI allowlist for initiating its own test replica. The driver can access the network and system configuration outside Blood's capability checks.
