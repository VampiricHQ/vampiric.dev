# Coven and Fangmates on 512 MiB

We ran two more public Vampiric apps with the [same fixed offer as Nightwire](../writer-v1/). Each app shared one CPU, 512 MiB and no swap with its database. Each provider started from scratch with 10,000 fictional members and 250,000 related records. After 100 warmup reads, the driver scheduled 600 actions over 60 seconds.

These are exploratory observations from December 30, 2026 on a shared Linux development machine. The load generator ran on a separate physical core. Other work on the machine included building and checking the static report. We ran Coven first, then Fangmates. Each app used embedded Hemocortex, Hemocortex Server, SQLite, PostgreSQL, MySQL and MongoDB in that order. Each got one attempt. Faster responses at this load cannot establish maximum throughput or a repeatable ranking.

## Coven

**Both Hemocortex modes, SQLite and PostgreSQL completed all 600 actions** without HTTP retries. Each verified the page history and 260,120 records after reopening. The minute included 420 feed reads, 60 individual post reads, 60 invitations and 60 new posts.

![Coven latency. Shorter bars are faster. SQLite and PostgreSQL had the lowest p95 in their respective groups.](coven-latency.svg)

| Database | On time | Median | P95 | P99 | Peak | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Hemocortex embedded](coven-micro/hemocortex-embedded.json) | 600/600 | 25.21 ms | 47.28 ms | 56.02 ms | 511.5 MiB | Verified |
| [SQLite 3.54.1](coven-micro/sqlite.json) | 600/600 | 16.12 ms | 28.52 ms | 32.45 ms | 28.9 MiB | Verified |
| [Hemocortex server](coven-micro/hemocortex-server.json) | 600/600 | 22.87 ms | 46.09 ms | 55.08 ms | 289.3 MiB | Verified |
| [PostgreSQL 18.6](coven-micro/postgresql.json) | 600/600 | 3.50 ms | 15.45 ms | 20.67 ms | 274.0 MiB | Verified |
| [MySQL 8.4.13](coven-micro/mysql.json) | — | — | — | — | — | Out of memory |
| [MongoDB 8.0.40](coven-micro/mongodb.json) | — | — | — | — | — | Incomplete evidence |

Hemocortex Server used 289.32 MiB at the measured peak. Embedded Hemocortex used 511.50 MiB, leaving less than 1 MiB free. SQLite was 1.66× faster at p95 than embedded Hemocortex. PostgreSQL was 2.98× faster at p95 than Hemocortex Server.

The service manager reported an out-of-memory kill at 512 MiB after 6.099 seconds for MySQL during startup. For MongoDB, the HTTP driver reported a timeout before a complete window was available. The service exited after 24.735 seconds without an out-of-memory event. We retained a missing-evidence record. Neither attempt produced a verified latency or a throughput bound.

[Run Coven locally](https://github.com/VampiricHQ/coven#run-locally) · [Per-action results](coven-results.json) · [Trial hashes](coven-micro.sha256)

## Fangmates

**Both Hemocortex modes, SQLite, PostgreSQL and MongoDB completed all 600 actions** without HTTP retries. They verified the page history and 260,186 records after reopening. The minute included 360 discovery views, 180 decisions and 60 match views.

![Fangmates latency. Shorter bars are faster. SQLite and PostgreSQL had the lowest p95 in their respective groups.](fangmates-latency.svg)

| Database | On time | Median | P95 | P99 | Peak | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Hemocortex embedded](fangmates-micro/hemocortex-embedded.json) | 600/600 | 47.31 ms | 81.98 ms | 136.53 ms | 407.6 MiB | Verified |
| [SQLite 3.54.1](fangmates-micro/sqlite.json) | 600/600 | 2.23 ms | 13.79 ms | 15.36 ms | 18.9 MiB | Verified |
| [Hemocortex server](fangmates-micro/hemocortex-server.json) | 600/600 | 44.63 ms | 77.42 ms | 118.67 ms | 253.1 MiB | Verified |
| [PostgreSQL 18.6](fangmates-micro/postgresql.json) | 600/600 | 2.82 ms | 15.18 ms | 16.55 ms | 200.9 MiB | Verified |
| [MySQL 8.4.13](fangmates-micro/mysql.json) | — | — | — | — | — | Out of memory |
| [MongoDB 8.0.40](fangmates-micro/mongodb.json) | 600/600 | 5.84 ms | 16.84 ms | 23.14 ms | 363.1 MiB | Verified |

At p95, embedded Hemocortex took 5.94× as long as SQLite. Hemocortex Server took 5.10× as long as PostgreSQL and 4.60× as long as MongoDB. The decision path had the highest p95 for both Hemocortex modes, at 132.64 ms embedded and 95.56 ms over the server connection. This makes it a useful place to start profiling.

The service manager reported an out-of-memory kill at 512 MiB after 4.032 seconds for MySQL during startup. We retained the exclusion and left all measurements blank for that attempt.

[Run Fangmates locally](https://github.com/VampiricHQ/fangmates#run-locally) · [Per-action results](fangmates-results.json) · [Trial hashes](fangmates-micro.sha256)

## How to check the numbers

Lower latency and peak memory are better. More on-time successes are better. We start each timer at the scheduled arrival, so waiting, HTTP retries and redirects count. P95 is the 570th duration in 600 sorted observations. Peak memory covers the entire service during the timed minute, including file cache. The chart divides each database’s p95 by Hemocortex p95 in the same group. A value below one means a shorter response time than Hemocortex. An empty result is an exclusion. Operator classifications cannot prove a kernel event offline.

We rebuilt [Nightwire](https://github.com/VampiricHQ/nightwire/tree/daf25ee3409cc5652bf3a07de57a0f08a21f568c), [Coven](https://github.com/VampiricHQ/coven/tree/058b0d1f0b908b5afa7fa2c6a3a467d14b66e5c7) and [Fangmates](https://github.com/VampiricHQ/fangmates/tree/4366c807735346aa3468c571ce3db5cbfa4915ef) with Blood 0.0.24. All 18 small process-crash checks passed before recording these two large workloads. The [preflight archive](preflight/) contains the original reports and three normalized exports. These checks do not supply timing data. Nightwire’s [separate timed results](../writer-v1/) used the same application revisions. Some rebuilt Fangmates executable digests differ from the earlier preflight. Each archive binds its own [build list](builds.json), [software pins](pins.json) and [machine limits](environment.json).

To capture fresh samples, follow [the load procedure](../../host/LOAD.md) with the [capture driver](https://github.com/VampiricHQ/vampiric.dev/tree/9da825d1d8e77c012e4ea879f0833c7769ff16c4/benchmarks/database/host). Set `app=coven`, then `app=fangmates`. Keep the two sets of log files separate. Use the current verifier to recreate the published charts.

For **offline verification** start in this directory. No running database is required.

```sh
set -eu
archive=$PWD
out=$(mktemp -d)
cd ../../host
blood build db_host.main --frozen --release -o "$out/db_host"
"$out/db_host" --verify-profiles "$archive/preflight" 09dbdfcc8be6b472de532d4be33e328e8489136686a14cd5a6117d9393a3063e
for app in coven fangmates
do
  case "$app" in
    coven) pin=60b10b8852fd1802ceea4b49590ce358a863de0a8c4612f13c0239c585ea6284 ;;
    fangmates) pin=9fd97e8552edf2162c7e47614b7f95552e61977cbb120f293704b6cc12bdac30 ;;
  esac
  "$out/db_host" --audit-load "$archive" "$app" micro "$pin" > "$out/$app.json"
  "$out/db_host" --load-chart "$archive" "$app" micro "$pin" > "$out/$app.svg"
  cmp "$out/$app.json" "$archive/$app-results.json"
  cmp "$out/$app.svg" "$archive/$app-latency.svg"
done
```

The verifier checks command and database identities, workload digests, resource accounting and page histories. It checks recovered rows when a complete window exists. A successful replay prints the preflight digest and no differences. See the [archived test](../../host/communities_tests.blood).
