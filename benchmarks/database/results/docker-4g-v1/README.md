# Small-server measurements for the three Vampiric apps

**30 December 2026 · Linux x86-64 · unscored**. We put the HTTP driver, two web workers and each database in the same Docker container with **two CPUs, 4 GiB of RAM and no swap**. All three apps used the same Hemocortex engine in embedded and server mode. This comparison covers the six available configurations. It has no SurrealDB measurements. The apps remain self-run.

## Five-second bursts

Each application started with 10,000 fictional members and 250,000 related records. Each table cell shows successful actions out of 100, then **p95 latency in milliseconds** for runs that passed the checks. More successes and lower latency are better. Open a cell for its captured observations.

| Database | [Nightwire](https://github.com/VampiricHQ/nightwire#run-locally) | [Coven](https://github.com/VampiricHQ/coven#run-locally) | [Fangmates](https://github.com/VampiricHQ/fangmates#run-locally) |
| --- | --- | --- | --- |
| Hemocortex embedded | [100/100 · 24.8 ms](burst/nightwire-embedded.json) | [89/100 · excluded](burst/coven-embedded.json) | [81/100 · excluded](burst/fangmates-embedded.json) |
| SQLite | [100/100 · 31.7 ms](burst/nightwire-sqlite.json) | [100/100 · 48.4 ms](burst/coven-sqlite.json) | [100/100 · 14.9 ms](burst/fangmates-sqlite.json) |
| Hemocortex server | [100/100 · 26.9 ms](burst/nightwire-server.json) | [97/100 · excluded](burst/coven-server.json) | [90/100 · excluded](burst/fangmates-server.json) |
| PostgreSQL | [100/100 · 51.5 ms](burst/nightwire-postgres.json) | [100/100 · 21.3 ms](burst/coven-postgres.json) | [100/100 · 15.7 ms](burst/fangmates-postgres.json) |
| MySQL | [100/100 · 26.0 ms](burst/nightwire-mysql.json) | [100/100 · 12.4 ms](burst/coven-mysql.json) | [100/100 · excluded](burst/fangmates-mysql.json) |
| MongoDB | [100/100 · 29.1 ms](burst/nightwire-mongodb.json) | [No measurement](burst/coven-mongodb.failure) | [100/100 · 12.5 ms](burst/fangmates-mongodb.json) |

**Nightwire** passed all six runs. SQLite's p95 was 1.28× the embedded Hemocortex value. PostgreSQL's was 1.92× the Hemocortex server value and MongoDB's was 1.08×. MySQL's p95 was 3% shorter than the Hemocortex server's. These ratios use the unrounded measurements from one short run per cell. They do not predict maximum throughput or performance on the other applications.

**Coven and Fangmates** had 43 actions end with HTTP 503 in the two Hemocortex modes. Of those, 31 were reads that failed after one retry. The other 12 were writes that failed on the first attempt, including 10 swipe decisions, one friendship change and one publication. We did not retry those writes. All four databases matched the acknowledged writes after reopening. We excluded all four runs. They show no recorded out-of-memory event, memory-limit hit or swap use. The cause of the 503s remains open.

The Fangmates MySQL trial returned all 100 responses and passed recovery. It recorded zero successful resource monitor checks, so we excluded it too. The Coven MongoDB case timed out during an HTTP operation before a complete observation was available. We retained its failure record. Of the 18 configurations, **12 passed, five were excluded and one had no measurement**.

## One-minute follow-up

We repeated the four Hemocortex cases with 503s using fresh databases at ten scheduled actions per second. Each used the first 600 actions of the round-one trace. This changes both the rate and the duration. The results are separate from the bursts, and they do not establish the highest sustainable load.

| App and mode | Completed | Median | P95 | Peak through reopen | Verified rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Coven · embedded](minute/coven-embedded.json) | 600/600 | 112.1 ms | 306.0 ms | 410.5 MiB | 260,120 |
| [Coven · server](minute/coven-server.json) | 600/600 | 50.7 ms | 97.2 ms | 379.9 MiB | 260,120 |
| [Fangmates · embedded](minute/fangmates-embedded.json) | 600/600 | 88.7 ms | 188.5 ms | 317.0 MiB | 260,186 |
| [Fangmates · server](minute/fangmates-server.json) | 600/600 | 85.9 ms | 123.2 ms | 303.0 MiB | 260,186 |

**All 2,400 actions completed without retries** and the four reopened inventories matched. Coven embedded exceeded the 250 ms p95 target even at this lower rate. A successful request can still take longer than the target. The three other p95 values were below 250 ms. Lower latency and peak memory are better. The peaks include the load driver and fixture setup, so they do not measure database memory alone.

## Separate diagnostic retries

We repeated the two incomplete or unmonitored bursts on fresh databases with the same resource limits. [Fangmates on MySQL](repeat/fangmates-mysql.json) completed 100 of 100 actions at a p95 of 15.3 ms, recorded 51 successful monitoring checks and matched the expected inventory after reopening. [Coven on MongoDB](repeat/coven-mongodb.failure) timed out again during an HTTP action. Both original attempts remain in the table.

## Method and exclusions

- Each application and database pair ran together in its own ephemeral Ubuntu container, one trial at a time, on a shared workstation. The kernel and disk were shared with other activity. The database files used disk-backed Btrfs. Each container saw loopback only. The [runner](../../host/DOCKER.md) checked CPU quota, affinity, memory, swap and child processes. The peak includes provisioning, import, driver activity and reopening. The resource monitor sampled approximately every 100 ms.
- Each case used real sessions and forms. After 100 successful warmup reads, the client scheduled a new action every 50 ms for a burst or 100 ms for a minute, with paired actions sharing a scheduled time. The clock includes scheduling delays, the application response, any allowed GET retry and the page following a write. The p95 is the 95th of 100 sorted durations or the 570th of 600. We never retried a failed mutation as a new write.
- The [protocol](../../protocol.json) calls the larger fixture `scored`. That field describes the dataset. Every file here is marked `exploratory`. The separate capacity campaign needs independent pilot searches, paired rounds, an isolated driver and fresh measurements. It has no samples from this check.
- We checked [the qualified builds](../qualification-v2/builds.json), [native tools](../qualification-v2/environment.json) and [runtime dependencies](runtime.sha256). The [capture binary](https://github.com/VampiricHQ/vampiric.dev/tree/241f40349bdca54a419d1922d9e1cae06de7a4dc/benchmarks/database/host) and the later controller are separate. The first cases used direct Docker invocations with the same resource limits and driver. The controller repeated those settings for the SQLite runs, the minute runs and the diagnostic retries.
- Earlier setup attempts failed before recording an action window. Nightwire MySQL lacked the MariaDB authentication plugin. Nightwire and Coven SQLite needed the matching math library. One Fangmates invocation preceded completion of its SQLite build. A minimal Nightwire kit also omitted the empty credential declaration. We restored the required files, verified a fresh run and used the pinned binaries throughout. Quick checks, setup attempts and deliberately refused limits are outside the table. The runner refused 3 GiB of memory, 1 GiB of permitted swap and a one-CPU quota in three separate tests.

## Verify offline

In a trusted checkout, start in `benchmarks/database/host` with Blood 0.0.24 installed. The archived checksums cover all observations. The offline verifier recomputes response counts, timing, read order and recovered inventory. For incomplete read histories it checks the acknowledged writes without treating the missing reads as verified. A changed file, mismatched digest or inconsistent report fails verification. The two timeout records contain no timings to replay.

```sh
set -eu
archive=../results/docker-4g-v1
(cd "$archive" && sha256sum -c SHA256SUMS)
tools=$(mktemp -d)
blood build db_host.main --release --frozen -o "$tools/verify"
while read -r digest name; do
  case "$name" in
    burst/*.json|minute/*.json|repeat/*.json)
      printf '%s ' "$name"
      "$tools/verify" --audit-container "$archive/$name" "$digest"
      ;;
  esac
done < "$archive/SHA256SUMS"
```

An excluded check can replay successfully. A checksum binds published bytes to a revision and cannot attest to an operator's machine. Follow [the container guide](../../host/DOCKER.md) to run new trials.
