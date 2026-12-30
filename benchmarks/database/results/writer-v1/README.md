# Nightwire on 512 MiB with the new writer

**Hemocortex Server, SQLite, PostgreSQL and MongoDB completed all 600 actions without an HTTP retry.** Each matched the page history and all 260,174 expected records after reopening. Embedded Hemocortex and MySQL reached the memory limit. Each configuration had one turn on December 30, 2026.

![Comparing embedded and server databases. Shorter bars are faster. SQLite passed in the embedded group. PostgreSQL recorded the lowest verified server p95, followed by MongoDB and Hemocortex.](latency.svg)

## Comparing Embedded Databases

| Database | On time | Median | P95 | P99 | Peak | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Hemocortex embedded](nightwire-micro/hemocortex-embedded.json) | — | — | — | — | — | Out of memory |
| [SQLite 3.54.1](nightwire-micro/sqlite.json) | 600/600 | 12.80 ms | 14.94 ms | 19.21 ms | 42.1 MiB | Verified |

The Linux service manager recorded an out-of-memory kill after 21.851 seconds for embedded Hemocortex. The app and database reached a lifetime peak of 512 MiB. We have no complete sample to compare with SQLite in this group.

## Comparing Server Databases

| Database | On time | Median | P95 | P99 | Peak | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Hemocortex server](nightwire-micro/hemocortex-server.json) | 600/600 | 11.38 ms | 24.88 ms | 30.37 ms | 401.0 MiB | Verified |
| [PostgreSQL 18.6](nightwire-micro/postgresql.json) | 600/600 | 13.79 ms | 18.45 ms | 21.91 ms | 363.9 MiB | Verified |
| [MySQL 8.4.13](nightwire-micro/mysql.json) | — | — | — | — | — | Out of memory |
| [MongoDB 8.0.40](nightwire-micro/mongodb.json) | 600/600 | 9.25 ms | 23.24 ms | 26.93 ms | 323.6 MiB | Verified |

- **Median latency.** MongoDB was quickest. Half the actions on Hemocortex finished within 11.38 ms versus 13.79 ms on PostgreSQL, a 1.21× speedup at the median.
- **Tail latency.** PostgreSQL was quickest at p95. Hemocortex took 1.35× as long as PostgreSQL and 1.07× as long as MongoDB at that percentile. The chart gives each competitor’s time divided by Hemocortex time, so smaller ratios favour the competitor. The ratios describe response times at the same offered load.
- **Memory.** Hemocortex used the most memory among the completed server runs. MySQL ran out of memory before readiness. The service manager recorded a 512 MiB lifetime peak and a kill after 5.808 seconds. Neither memory exclusion produced a complete report.

The order was embedded Hemocortex, Hemocortex Server, SQLite, PostgreSQL, MySQL, MongoDB. The [earlier experiment](../snapshots-v1/) used previous releases of the applications and database. The new app includes [a fix for MongoDB exports](https://github.com/VampiricHQ/nightwire/commit/6293ae5fde2ea1556f921e756a5bf7f38706b0e2) and the Hemocortex changes. Do not calculate cross-run speedups from different builds. SurrealDB appears in the [separate database operation tests](https://github.com/VampiricHQ/hemocortex/tree/7ccfb44930301f1f5a12ae958d774cfc13458770/bench/preview), outside this six-configuration app protocol.

## What survived the restart

Before the large trial, we stopped each app and its database with SIGKILL and reopened the stored data in a new process. **All 18 cases passed.** We checked 1,800 actions plus 174 probes. Each app produced one identical normalized export across all six configurations. This tests a process crash while the operating system remains up. The [recovery procedure](../../profiles/) explains the checks.

| App and source revision | Actions per run | Extra probes | Records per recovered store |
| --- | ---: | ---: | ---: |
| [Nightwire](https://github.com/VampiricHQ/nightwire/tree/daf25ee3409cc5652bf3a07de57a0f08a21f568c) | 100 | 7 | [1,129](preflight/500c6f3c91323e615ab6bdfa4f4d7120a67ab87a7c70412da9f8c3a44ff1b9bc.jsonl) |
| [Coven](https://github.com/VampiricHQ/coven/tree/058b0d1f0b908b5afa7fa2c6a3a467d14b66e5c7) | 100 | 12 | [1,119](preflight/83baf54327110ed0825174254b198aaea3fb841c37c7e7ced986ba616b0b5925.jsonl) |
| [Fangmates](https://github.com/VampiricHQ/fangmates/tree/4366c807735346aa3468c571ce3db5cbfa4915ef) | 100 | 10 | [1,131](preflight/a7284a436f512d67b7d33b55d31c40d4f44a4813344ab24514a5d9f77f520be2.jsonl) |

All three apps use [Hemocortex 7ccfb44](https://github.com/VampiricHQ/hemocortex/tree/7ccfb44930301f1f5a12ae958d774cfc13458770) and [vamp_hemocortex 9d7a2ff](https://github.com/VampiricHQ/vamp_hemocortex/tree/9d7a2ff687c02b67a3fd5ddd129680b11d2e5a10). The server launcher lets clients back off while it finishes the active writer’s commit. [Earlier paired runs](../burst-v1/) isolated the effect of reducing table copies and index work using that launcher. Those four runs used a different app build and are separate from this comparison.

## Check these results

[Run Nightwire yourself](https://github.com/VampiricHQ/nightwire#run-locally) with Git and Blood 0.0.24. Its quickstart uses embedded Hemocortex and a local journal. The [bundled server](https://github.com/VampiricHQ/nightwire/blob/main/docs/hemocortex-0.0.1.md) runs the same engine in another process. Both modes share the app’s models and SQL interface.

For measurement details, see the [fixed-load procedure](../../host/LOAD.md), [protocol](../../protocol.json), [inputs and versions](pins.json), [binaries and settings](builds.json) and [host](environment.json). The [driver](https://github.com/VampiricHQ/vampiric.dev/tree/9da825d1d8e77c012e4ea879f0833c7769ff16c4/benchmarks/database/host) ran on CPU 8. The application and its database shared CPU 0, 512 MiB and zero swap. Each attempt started with a new store. After import and 100 warmup reads, the driver scheduled 420 ranking reads, 120 votes and 60 replies in one minute. P95 includes queueing and redirects. The memory column is the service’s peak during the measured window, including charged file cache. One trial per configuration on a shared development machine cannot determine sustained capacity or repeatability.

### Reproduce the chart offline

Start in this directory with Blood 0.0.24. The verifier checks all 18 restart cases, input and executable digests, action timing, page history and recovered data. It suppresses time ratios whenever the Hemocortex baseline in that group fails. A bare failure file preserves an operator’s classification. It cannot prove a kernel event.

```sh
set -eu
archive=$PWD
out=$(mktemp -d)
cd ../../host
blood build db_host.main --release --frozen -o "$out/db_host"
"$out/db_host" --verify-profiles "$archive/preflight" d06216a4979b03ed67623213dc33661652508e5a00603e2657dc5d1b7792d17b
pin=77e864561ad24d56f7dc27520d22b4b2d83ffd6ac098f4ec172c297cbcf4063b
"$out/db_host" --audit-load "$archive" nightwire micro "$pin" > "$out/results.json"
"$out/db_host" --load-chart "$archive" nightwire micro "$pin" > "$out/latency.svg"
cmp "$out/results.json" "$archive/results.json"
cmp "$out/latency.svg" "$archive/latency.svg"
```

The two comparisons should print nothing. [Raw windows](nightwire-micro/), [checksums](nightwire-micro.sha256) and [per-action results](results.json) are available separately.

## Separate allocator experiment

We repeated the two embedded configurations with glibc limited to one allocation arena for the entire service. This can reduce memory used by worker threads, which may also spend more time waiting for the allocator. We kept the same release binaries, limits, durability, scheduling and fixture. The [only driver change](../seek-v1/arena.patch) sets `MALLOC_ARENA_MAX=1` on the transient service. These two trials do not replace the main results.

| Database with one arena | On time | Median | P95 | P99 | Peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Hemocortex embedded](one-arena/hemocortex-embedded-audit.json) | 600/600 | 12.91 ms | 30.39 ms | 36.20 ms | 268.9 MiB |
| [SQLite](one-arena/sqlite-audit.json) | 600/600 | 12.76 ms | 14.50 ms | 16.20 ms | 41.3 MiB |

Both reopened 260,174 records with zero HTTP retries. SQLite was **2.10× faster at p95** and used about one sixth of the peak memory. The previous [embedded experiment](../seek-v1/) showed the same direction of change for Hemocortex on this host. Repeat on another host before choosing a default.

To try the setting on Linux with glibc, prepare a private store as described in [Run locally](https://github.com/VampiricHQ/nightwire#run-locally). Replace just the server invocation with this command. The setting applies only to that process.

```sh
MALLOC_ARENA_MAX=1 tmp/nightwire server --database tmp/demo.hcx --port 13101 --workers 2
```

To repeat, build a second copy of the driver at `9da825d` with [the same allocator patch](../seek-v1/#repeat-with-a-local-build) and use the same [fixed load](../../host/LOAD.md) for `embedded` then `sqlite` in a fresh output directory. To check these reports offline, continue in the offline verification shell above.

```sh
dir="$archive/one-arena"
(cd "$dir" && sha256sum -c SHA256SUMS)
for name in hemocortex-embedded sqlite
do
  file="$dir/$name.json"
  digest=$(sha256sum "$file" | cut -c1-64)
  "$out/db_host" --audit-window "$file" "$digest" > "$out/$name.json"
  cmp "$out/$name.json" "$dir/$name-audit.json"
done
```
