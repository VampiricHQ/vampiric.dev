# Nightwire at 10 actions per second

**Later builds.** The [new comparison](../writer-v1/) includes the writer changes and the MongoDB export fix. This archive preserves the original six attempts.

On December 30, 2026 we ran [Nightwire](https://github.com/VampiricHQ/nightwire#run-locally) with a fresh database for each of six configurations. **SQLite and PostgreSQL completed all 600 actions and passed the restart check.** Neither Hemocortex mode passed this time, so there is no Hemocortex speed ratio. One trial per configuration on a shared development machine cannot establish sustained capacity.

![Comparing embedded and server databases. SQLite and PostgreSQL passed. Four attempts were excluded.](latency.svg)

The app and database shared one logical CPU and 512 MiB with no swap. The driver ran on another physical core. We loaded 10,000 people and 250,000 related records, ran 100 warmup reads, then scheduled the same minute of ranked reads, votes and replies. P95 includes the wait from each scheduled arrival through the final page. Shorter times and lower peaks are better. More on-time successes are better.

| Attempt in run order | On-time successes | Verified p95 | Peak during measurement | Outcome |
| --- | ---: | ---: | ---: | --- |
| [Hemocortex embedded](nightwire-micro/hemocortex-embedded.json) | — | — | — | Out of memory |
| [Hemocortex server](nightwire-micro/hemocortex-server.json) | 588/600 | — | 419.2 MiB | 12 HTTP failures |
| [SQLite 3.54.1](nightwire-micro/sqlite.json) | 600/600 | 14.44 ms | 42.1 MiB | Verified 260,174 rows after reopening |
| [PostgreSQL 18.6](nightwire-micro/postgresql.json) | 600/600 | 17.36 ms | 344.5 MiB | Verified 260,174 rows after reopening |
| [MySQL 8.4.13](nightwire-micro/mysql.json) | — | — | — | Out of memory during startup |
| [MongoDB 8.0.40](nightwire-micro/mongodb.json) | 600/600 | — | 316.9 MiB | Reopened export failed |

## What the failures mean

The [subsequent Hemocortex experiment](../seek-v1/) kept the same workload and used a new engine build. It includes a successful embedded run with one glibc arena. Its reports are separate from this comparison.

- The systemd user manager recorded `oom-kill` for embedded Hemocortex after 41.124 seconds and for MySQL after 4.853 seconds. Both services reached a 512 MiB lifetime peak. Neither produced a complete report. The archive contains operator classifications for those cases. The offline verifier cannot reconstruct a kernel event from a failure code.
- Hemocortex server stayed below the limit. Ten ranking actions, one vote and one reply returned 503. Each reported five active requests and no database timing. The driver recorded ten read retries. The recovered inventory matched, but missing page and timing evidence prevents validation of the whole history. The [earlier rehearsal](../rehearsal-v1/) hit the memory limit with an older build. These runs changed more than one component.
- MongoDB returned every scheduled page, but the offline exporter failed after the timed window. The archive cannot verify the recovered records. That exclusion does not establish data loss. A [separate run with an updated exporter](../mongo-export-v1/) verified all 260,174 recovered records.

## Reproduce the evidence

All [18 crash-recovery checks](preflight/) passed on the smaller fixtures before these measurements. These cover three applications with each provider. A small-fixture pass does not waive the large-fixture restart check. The [pins](pins.json), [build list](builds.json) and [host environment](environment.json) identify the run. The public apps used [Hemocortex 17437ae](https://github.com/VampiricHQ/hemocortex/tree/17437aef3e80d4a6dae3296966b1d8513d4c45b0) and [vamp_hemocortex 32d8d1e](https://github.com/VampiricHQ/vamp_hemocortex/tree/32d8d1eeb2f31a03eb026b9b77879ca51628fbb0) in both modes.

The [measurement driver](https://github.com/VampiricHQ/vampiric.dev/tree/9da825d1d8e77c012e4ea879f0833c7769ff16c4/benchmarks/database/host) used the [fixed-load procedure](../../host/LOAD.md). The later chart labels in this archive spell out the exclusions. Review [per-action metrics](results.json) and the [file hashes](nightwire-micro.sha256). For offline replay, use Blood 0.0.24 from [host](../../host/) at the revision containing this archive.

```sh
set -eu
dir=../results/snapshots-v1
out=$(mktemp -d)
blood build db_host.main --release --frozen -o "$out/db_host"
"$out/db_host" --verify-profiles "$dir/preflight" 20be7a4e5d0c8b0e8aca29e7e92e7c73308a9f13ea8c5c8cbeb6113d1d89eace
digest=13caecd150e58bbd95d71be14c04ed3324b8dab75292b44adf1bbcde56122d95
"$out/db_host" --audit-load "$dir" nightwire micro "$digest" > "$out/results.json"
"$out/db_host" --load-chart "$dir" nightwire micro "$digest" > "$out/latency.svg"
cmp "$out/results.json" "$dir/results.json"
cmp "$out/latency.svg" "$dir/latency.svg"
```

The two comparisons should print nothing. This experiment has no capacity rounds or production recommendation.
