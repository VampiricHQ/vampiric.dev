# How an indexed join changed Fangmates latency

Fangmates checks a visitor’s handle before showing a private page. The benchmark starts with two independent handles per member and one shared room. The original plan joined all 20,000 visitor rows to that room, then checked the handle and expiry. Even a missing handle paid for the whole join. A decision and the page it redirects to can repeat the lookup.

[The new plan](https://github.com/VampiricHQ/hemocortex/commit/47d6855763a04501d8493e249f5d8acf44bd2662) looks up the visitor first, then probes the room and checks the complete filter. With 20,000 visitors the [engine test](https://github.com/VampiricHQ/hemocortex/blob/47d6855763a04501d8493e249f5d8acf44bd2662/engine/join_seek_tests.blood) counts **two rows visited for a hit and zero for a miss**, down from 40,000 visits each. These counts cover the one query. The charts time the whole HTTP action.

The optimization applies when both tables have maintained row size bounds, the inner join and filters are safe to evaluate, and even the full product fits the original limits. The engine falls back to the prior scan when it cannot prove that skipping rows preserves errors. The journal, commit syncs and application SQL stayed the same.

## Method

We ran [Fangmates locally](https://github.com/VampiricHQ/fangmates#run-locally) on December 30, 2026. Each trial started with 10,000 fictional members, 240,000 decisions and 10,000 matches. After 100 warmup reads, the driver scheduled 360 discovery pages, 180 decisions and 60 match pages over a minute. App and database shared CPU 0, 512 MiB and no swap. The driver ran on CPU 8. Other work on this Linux development machine included builds and tests on other cores.

We measured the server first and embedded second. Each mode ran the original build, the updated build twice, then the original build again. Each table keeps that order. All times include queueing and redirects from scheduled arrival to final response. Lower latency, CPU time and peak memory are better. Ratios divide the original p95 by the updated p95 within a pair.

The 180 decisions include 168 separately scheduled choices and six pairs of simultaneous likes. We show both subsets alongside the full p95. For a set of 12, the nearest-rank p95 is the slowest sample. A solo arrival can still overlap a preceding request. CPU is the measured service CPU time for the minute. Peak includes charged file cache.

## Hemocortex Server

P95 improved by **1.57× and 1.63×**. CPU time fell 45% and 46%. Peak memory fell 6.1 MiB in one pair and rose 1.6 MiB in the other.

![Server latency on Fangmates. Shorter bars are faster. P95 changed from 77.6 to 49.4 ms and from 78.7 to 48.4 ms.](server/latency.svg)

| Run | Median | P95 | P99 | Decision p95 | Solo p95 | Simultaneous p95 | CPU | Peak |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [before-1](server/before-1.json) | 45.23 ms | 77.61 ms | 124.42 ms | 113.99 ms | 79.29 ms | 149.56 ms | 29.57 s | 253.3 MiB |
| [after-1](server/after-1.json) | 26.45 ms | 49.44 ms | 67.93 ms | 62.17 ms | 50.36 ms | 123.85 ms | 16.15 s | 247.2 MiB |
| [after-2](server/after-2.json) | 25.09 ms | 48.38 ms | 77.28 ms | 68.80 ms | 49.54 ms | 97.01 ms | 16.06 s | 237.8 MiB |
| [before-2](server/before-2.json) | 45.70 ms | 78.74 ms | 107.20 ms | 98.30 ms | 81.99 ms | 146.62 ms | 29.97 s | 236.2 MiB |

[Server CSV](server/summary.csv) · [Hashes](server/SHA256SUMS)

## Embedded Hemocortex

P95 improved by **1.63× and 1.64×**. Both pairs used about 46% less CPU time and 32.5 MiB less peak memory. Both builds took longer in the second pair. Additional compilation and test work on the shared host overlapped these measurements. Two pairs do not establish the cause of that variation.

![Embedded latency on Fangmates. Shorter bars are faster. P95 changed from 83.6 to 51.4 ms and from 96.0 to 58.5 ms.](embedded/latency.svg)

| Run | Median | P95 | P99 | Decision p95 | Solo p95 | Simultaneous p95 | CPU | Peak |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [before-1](embedded/before-1.json) | 48.30 ms | 83.65 ms | 137.92 ms | 131.92 ms | 85.78 ms | 160.63 ms | 32.01 s | 408.3 MiB |
| [after-1](embedded/after-1.json) | 26.85 ms | 51.44 ms | 77.81 ms | 75.52 ms | 52.45 ms | 92.20 ms | 17.19 s | 375.7 MiB |
| [after-2](embedded/after-2.json) | 30.74 ms | 58.49 ms | 87.78 ms | 84.53 ms | 67.38 ms | 105.17 ms | 20.28 s | 380.9 MiB |
| [before-2](embedded/before-2.json) | 56.52 ms | 95.99 ms | 162.37 ms | 153.24 ms | 98.65 ms | 183.06 ms | 37.77 s | 413.5 MiB |

[Embedded CSV](embedded/summary.csv) · [Hashes](embedded/SHA256SUMS)

## Saving a choice and loading the next page

The largest reduction in all four pairs came **after the decision had been acknowledged**. Each decision includes a POST to submit the choice and a GET to follow the redirect. Both can look up the visitor. The CSV separates their mean durations across the 180 decisions in each run. These are whole HTTP requests. The POST includes application work as well as the database transaction.

| Mode and pair | POST before | POST after | GET before | GET after |
| --- | ---: | ---: | ---: | ---: |
| Embedded · 1 | 32.94 ms | 20.62 ms | 49.08 ms | 26.40 ms |
| Embedded · 2 | 35.74 ms | 21.37 ms | 58.71 ms | 32.36 ms |
| Server · 1 | 31.13 ms | 21.14 ms | 44.22 ms | 23.88 ms |
| Server · 2 | 30.23 ms | 19.61 ms | 44.81 ms | 24.81 ms |

The POST starts when the driver sends the request and ends at its 303 response. The GET runs from the recorded read start to the final page. These means exclude the initial scheduling delay and the time between the two requests. The p95 charts above include both delays.

## What passed

Every window finished all 600 actions without HTTP errors or retries. All six pairs of likes overlapped in every trial. The page history matched the recorded actions and each restart verified the expected 260,186 records. The CSV files include action timings, total database calls and time spent waiting for those calls. The embedded windows each reported 9,600 database calls. The server windows ranged from 9,600 to 9,602.

These comparisons measure a change to Hemocortex. The [earlier six-configuration results](../communities-v1/#fangmates) used different binaries and a separate set of runs. Neither archive establishes the maximum sustainable request rate or a change to Vampiric’s default.

## Verify the eight runs offline

From this directory with Blood 0.0.24, run the following commands. The [verifier](../../host/join_pairs.blood) checks the sample hashes, recomputes the scheduled workloads, validates the HTTP history and recovered rows and ties both measurements for each build to the same executable. It checks the host, driver, warmup and input digests within each mode. The comparison uses the recorded resource counters. A replay cannot prove the physical hardware configuration independently.

```sh
set -eu
here=$PWD
out=$(mktemp -d)
cd ../../host
blood build db_host.main --release --frozen -o "$out/verify"
for mode in server embedded
do
  case "$mode" in
    server) pin=360a8f04c4c86d3a5e8864f9fce1317f5f0822ad7ec1d1e0178ac897f692a4d8 ;;
    embedded) pin=f46fa1780ab0b968c8f15afe30a8951dec967b7ec3fe4eff33fb5a8f9357794b ;;
  esac
  "$out/verify" --verify-join "$here/$mode" "$pin" > "$out/$mode.csv"
  "$out/verify" --join-chart "$here/$mode" "$pin" > "$out/$mode.svg"
  cmp "$out/$mode.csv" "$here/$mode/summary.csv"
  cmp "$out/$mode.svg" "$here/$mode/latency.svg"
done
```

## Repeat on a disposable Linux machine

Use the [host prerequisites](../../host/README.md) and a private directory on disk. The server pair uses the very same application executable on both sides. The embedded candidate relinks the app with the new engine through its updated [Vampiric adapter](https://github.com/VampiricHQ/vamp_hemocortex/commit/5cec5ecb0d7c738381e46d17193cde237de5de6d). Its application sources match the original. The measured driver predates the comparison verifier. Use these exact versions to repeat the measurements.

```sh
set -eu
umask 077
work=$(mktemp -d "$HOME/fangmates.XXXXXXXX")
export TMPDIR="$work"
cd "$work"
git clone https://github.com/VampiricHQ/vampiric.dev.git site
git -C site checkout --detach f60631fe59298e2e8544504db6201072b302c22e
git clone https://github.com/VampiricHQ/hemocortex.git engine
git -C engine worktree add --detach ../candidate 47d6855763a04501d8493e249f5d8acf44bd2662
git -C engine checkout --detach 14547bc28a2414ca32409981d3dfbe2a27b86702
git clone https://github.com/VampiricHQ/fangmates.git before
git -C before worktree add --detach ../embedded fdb77288f6f4fa983370b6c85608071c8d8e0820
git -C before checkout --detach 4366c807735346aa3468c571ce3db5cbfa4915ef
mkdir -p server/tmp
git -C before archive HEAD | tar -x -C server
(cd before && blood run benchmark/build/main.blood -- --release)
cp before/tmp/bench_app server/tmp/
(cd embedded && blood run benchmark/build/main.blood -- --release)
(cd engine && blood build hc_server.main --release --frozen -o "$work/before/tmp/demo_db")
(cd candidate && blood build hc_server.main --release --frozen -o "$work/server/tmp/demo_db")
cd site/benchmarks/database/host
blood build db_host.main --release --frozen -o "$work/db_host"
for mode in server embedded
do
  mkdir "$work/$mode-runs"
  for name in before-1 after-1 after-2 before-2
  do
    app=before
    case "$name" in after-*) app=$mode ;; esac
    taskset -c 8 "$work/db_host" --trial micro 0 fangmates "$work/$app" "$mode" scored 1 600 \
      > "$work/$mode-runs/$name.json" 2> "$work/$mode-runs/$name.log"
  done
  (cd "$work/$mode-runs" && sha256sum before-1.json after-1.json after-2.json before-2.json > SHA256SUMS && sha256sum SHA256SUMS)
done
```

Keep any incomplete attempt and inspect the private logs before using the verifier on a new directory. Only publish samples after checking their contents. A new run has its own hashes and timings. The `scored` argument selects the large fixture. These are **exploratory** one-minute windows. The [sustained capacity study](../../host/CAMPAIGN.md) still requires independent pilots and six rounds under each budget.
