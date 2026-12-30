# Do the six databases save the same changes?

These [protocol v3](../protocol.json) checks exercise the three Vampiric applications on a local Linux x86-64 host. Each case starts with **100 fictional members and 1,000 related records**. It uses 100 scheduled actions from round one, seed 1729. Warmup, form preparation and extra permission and replay checks are separate. The goal is to check answers, so the driver runs the actions in order except for the two simultaneous requests in Nightwire and Fangmates.

## Results from December 29, 2026

**All 18 cases passed.** The [saved reports](quick/) cover 1,800 actions and 174 additional checks. Each app produced one byte-identical normalized export across all six configurations after recovery. These are correctness results. The timestamps do not support a throughput comparison.

| Recovered application | Hemocortex embedded | Hemocortex server | SQLite | PostgreSQL | MySQL | MongoDB |
| --- | --- | --- | --- | --- | --- | --- |
| [Nightwire records](quick/500c6f3c91323e615ab6bdfa4f4d7120a67ab87a7c70412da9f8c3a44ff1b9bc.jsonl) | [100/100](quick/nightwire-hemocortex-embedded.json) | [100/100](quick/nightwire-hemocortex-server.json) | [100/100](quick/nightwire-sqlite.json) | [100/100](quick/nightwire-postgresql.json) | [100/100](quick/nightwire-mysql.json) | [100/100](quick/nightwire-mongodb.json) |
| [Coven records](quick/83baf54327110ed0825174254b198aaea3fb841c37c7e7ced986ba616b0b5925.jsonl) | [100/100](quick/coven-hemocortex-embedded.json) | [100/100](quick/coven-hemocortex-server.json) | [100/100](quick/coven-sqlite.json) | [100/100](quick/coven-postgresql.json) | [100/100](quick/coven-mysql.json) | [100/100](quick/coven-mongodb.json) |
| [Fangmates records](quick/a7284a436f512d67b7d33b55d31c40d4f44a4813344ab24514a5d9f77f520be2.jsonl) | [100/100](quick/fangmates-hemocortex-embedded.json) | [100/100](quick/fangmates-hemocortex-server.json) | [100/100](quick/fangmates-sqlite.json) | [100/100](quick/fangmates-postgresql.json) | [100/100](quick/fangmates-mysql.json) | [100/100](quick/fangmates-mongodb.json) |

The [capture build](https://github.com/VampiricHQ/vampiric.dev/tree/b15b72721c41395629d310a93e427b836160c2dc/benchmarks/database) recorded the executable and image hashes in each report. The two MongoDB helpers had SHA-256 digests `bfd5737120e2ba47bce97b01655289189d01d6b173372430f831e0ad03c619bf` for initialization and `0d2cf2a165959af33f489e43b896237c38e5a8d1ecfa145c093e0cb23d09064e` for inspection.

## What should be left after a crash?

| Application source and benchmark build | Recovered records per provider | What a visitor should see |
| --- | ---: | --- |
| [Nightwire](https://github.com/VampiricHQ/nightwire/tree/8550a6d7558ded30cb0a2a1783c7098f2150d924/benchmark) | 1,129 | Tied stories start in the order 7, 42. Twenty votes, including two racing submissions from Sol, give story 42 exactly 19 points. The ten new replies belong to the right roots. A cross-thread parent gets 422. |
| [Coven](https://github.com/VampiricHQ/coven/tree/b0590ea6008681783c612fbabb21754d7782eb8b/benchmark) | 1,119 | Ten new invitations and ten posts. After the block Sol accepts Mira’s existing invitation, then Mira removes the friendship. Sol loses both feed and direct access to post 42. Ren keeps access. This leaves 209 friendships and 810 posts. |
| [Fangmates](https://github.com/VampiricHQ/fangmates/tree/bfac810d4562e8ac644e438947260aa62c7d14d4/benchmark) | 1,131 | Thirty decisions create one new match. Mira and Sol can open the chat before either retries. Both repeat their original like. Ren gets 404 on read and on a message with a valid form token and nonce. There are 930 choices and 101 matches. |

The [HTTP driver](../host/replay.blood) reads real forms, signs each request with the visitor’s session proof and follows the validated redirects. It connects both sockets before sending either racing request and submits both before reading a response. The observed intervals establish overlapping client requests. The server may serialize them. The [independent model](../harness/preflight.blood) checks rank, visible post count and ordered IDs, permitted profiles, participants, and the single completing like. The two vote IDs share one logical effect. Either like may create the match. The extra Coven feed request uses a cursor before ID 43 so that the 50-row page cannot hide a stale permission decision.

The runner kills the application and any separate database process with SIGKILL. It opens the same file or restarts the same container on its existing volume, exports all logical records in a new process, and checks access through a restarted application. This tests recovery after process loss on a running host. It leaves the host’s filesystem cache intact. It cannot establish behavior under hardware failure, host power loss, replica failover or sustained load.

## Check the evidence offline

Run in [host](../host) with Blood 0.0.24. The hash covers each filename, LF and exact report bytes in protocol order. Each report includes the digest of its sorted, normalized export. Identical exports share a single file. The [verifier](../host/profiles.blood) regenerates the fixture and trace, validates all 100 HTTP receipts and the additional probes, checks recorded settings, and compares every field to [independently calculated records](../harness/reconcile.blood). Canonical rows exclude session keys, physical order, provider-specific IDs on natural-key relationships, and clock metadata. Newly allocated post and reply IDs must follow serial request order. A missing case, altered record, changed provider, unsupported setting, invalid response or failed restart prevents a complete result.

```sh
blood check --frozen
blood lint --frozen
blood test --frozen
blood test --frozen --engine native
blood run --frozen -- --verify-profiles ../profiles/quick 1a1a85347f8857a99146e4b546a3c8054a93db18932d09c211d92e30a917346d
```

Every report is unscored. HTTP timestamps are used to check overlap. They exclude some follow-up work and must never be interpreted as latency samples. The verifier cannot authenticate the machine that produced the reports. To repeat the runtime checks, use the following steps.

In six separate copies of the archive, I changed one item at a time. The verifier reported each of these failures before accepting any results.

| Deliberate change | Diagnostic |
| --- | --- |
| Repeat Sol’s vote for story 42 | `duplicate vote` |
| Show post 42 in Sol’s feed after removal | `stale private post` |
| Delete the acknowledged Mira and Sol match | `missing acknowledged match` |
| Identify a standalone server as embedded | `wrong backend identity` |
| Report NORMAL synchronization for SQLite | `unverified backend settings` |
| Append one blank line to a valid report | `changed trial archive` |

The [model tests](../harness/reconcile_tests.blood) also cover the two allowed match creators, a missed race, duplicate matches, wrong vote totals, post ordering and changed profile text.

## Build the applications

Keep the checkout path short. The MySQL preflight needs room for a temporary subdirectory and a Unix socket within the Linux limit of 107 pathname bytes. The driver checks this before starting the MySQL container.

Use fresh sibling checkouts of the three linked app commits, [Hemocortex](https://github.com/VampiricHQ/hemocortex/tree/f8f626ccfdae1fad93928560555a0b90d45434ef) and this revision of `vampiric.dev`. Set `base` to the absolute path to their parent. Use Blood 0.0.24, native release builds, the SQLite 3 development library and CLI, MariaDB Connector/C 3.x, and the [MongoDB C Driver 2.x](../mongodb/README.md). Keep checkouts clean. All executables and servers in this exercise must be trusted. Never route public traffic to them.

```sh
set -eu
umask 077
base=/absolute/path/to/checkouts
suite="$base/vampiric.dev/benchmarks/database"
tools=$(mktemp -d)
for app in nightwire coven fangmates; do
  cd "$base/$app"
  mkdir -p tmp
  blood build demo_db.main --release --frozen -o tmp/demo_db
  blood run benchmark/build/main.blood -- --release
  if test "$app" = coven; then
    blood run benchmark/build/main.blood -- --mysql
    blood run benchmark/build/main.blood -- --mongo
  else
    blood run benchmark/build/main.blood -- --mysql --release
    blood run mongodb/http/build/main.blood -- --benchmark --release
  fi
  (cd "$suite/sqlite" && blood run build/main.blood -- "$base/$app")
done
(cd "$base/hemocortex/bench/preview/replica" && blood build replica.main --release --frozen -o "$tools/init_replica")
(cd "$suite/mongodb/inspect" && blood build mongo_inspect.main --release --frozen -o "$tools/inspect")
cd "$suite/host"
blood build db_host.main --release --frozen -o "$tools/db_host"
```

## Run the checks

Use a local Linux Docker daemon on `/var/run/docker.sock` with `postgres:18`, `mysql:8.4` and `mongo:8.0` already available. Check the saved image IDs under `result.backend.image` when reproducing the same versions. Use disk-backed storage in the app checkouts and Docker volumes. The runner creates a fresh directory below each app’s ignored `tmp/` and new containers with disposable volumes. PostgreSQL and MongoDB listen on ephemeral IPv4 loopback ports. MongoDB is an unauthenticated single-member replica. MySQL uses a local socket and has networking disabled. Use an isolated host. Cleanup runs on ordinary errors. A forcibly stopped driver can leave its own containers behind.

```sh
"$tools/db_host" --profiles "$base" "$tools/run" "$tools/init_replica" "$tools/inspect"
"$tools/db_host" --verify-profiles "$tools/run"
```

The output directory must be new. The command records each failure and continues independent cases. A fresh run produces different request times and may produce a different completion order for the paired likes. To investigate one case, run a single check from the same directory.

```sh
"$tools/db_host" --preflight nightwire "$base/nightwire" hemocortex-server
"$tools/db_host" --preflight fangmates "$base/fangmates" mongodb "$tools/init_replica" "$tools/inspect"
```

## Connections and commit guarantees

The reports distinguish the connector configuration enforced in code from the observed catalog, executable hashes and settings obtained at runtime. The SQL applications use their own frozen package locks. The normal SQLite application path uses Blood’s bsqlite defaults. The comparison uses the separate native build below.

| Provider | Operations and evidence |
| --- | --- |
| Hemocortex embedded | One owner, two workers, [Vampiric adapter](https://github.com/VampiricHQ/vamp_hemocortex/tree/140121bbd1ef667fa0e21f6da6fe627b0b3d103d). The build version comes from the same locked server package. A [journal reader](../host/catalog.blood) checks the v2 marker, frame checksums and sequence and extracts table and explicit index names. |
| Hemocortex server | Two worker connections to a standalone local server. The provider announces its version and PID. Both modes use [the same engine](https://github.com/VampiricHQ/hemocortex/tree/e68344cb275d5faeff741c2b19ef74a5cbe32e75) and sync both the journal and marker directory before acknowledging a write. |
| SQLite 3.54.1 | [Native SQLite](../sqlite/) verifies WAL, FULL, foreign keys, a 500 ms busy timeout and read isolation on every connection. One connection per worker. The host requires the loaded library and rechecks file integrity, journal mode and index names via the read-only CLI. |
| PostgreSQL 18.6 | Blood sql.pg with a four-connection limit. Writer locks and read committed transactions, with repeatable read for the Nightwire and Coven projections. Read the live index definitions, fsync, full-page writes and synchronous commit before and after restart. |
| MySQL 8.4.13 | Two single-worker app processes share the database, each with its own socket. The competing requests use separate listeners. InnoDB writes serialize on a ledger row. Verify binary logging, both log sync settings, isolation, table engines and index column order. |
| MongoDB 8.0.40 | Two clients use native documents and snapshot transactions with journaled majority writes. Fangmates stores both directions and the match in a canonical pair document. The [inspector](../mongodb/inspect/) checks the primary, storage engine, replica policy, log activity, collections and indexes. |

All SQL builds keep a distinct vote key and increment the score inside the same transaction. Coven stores one canonical friendship edge with its requester. The two directed decisions and a canonical match are separate rows in Fangmates. The [staged application builders](../README.md) keep fixture loading and export commands out of ordinary deployments.

These trials cover the small fixture and the first complete trace block. The separate [three-member reference journeys](https://github.com/VampiricHQ/hemocortex/tree/19c2e35ec08f5a5d766d01972a8395913bea327d/bench/journeys) cover additional rollback and replay cases. Resource-constrained capacity trials require their own recovery evidence for the actual trace prefix and concurrent outcomes.
