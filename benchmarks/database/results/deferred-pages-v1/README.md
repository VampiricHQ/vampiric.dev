# Why four Vampiric workloads returned HTTP 503

**30 December 2026 · exploratory · 4 GiB, two CPUs, no swap.** Vampiric returned HTTP 503 when a fifth request arrived while all four slots were occupied. Sharing deferred snapshots and fetching only the requested page shortened the time Hemocortex kept the workers busy. With the original concurrency limits, the optimized engine completed **400 out of 400** actions on the same four five-second traces. It needed no retries. Every reopened inventory matched.

## Comparing the same successful requests

Each comparison used a fresh database with 10,000 members, 250,000 related records and 100 warmup reads. We offered five actions per second for a minute so the old engine could complete the same work as the new one. All 2,400 actions finished without errors or retries. Lower times are better. Each ratio divides the old 95th percentile by the new one. Open a median to inspect that run.

| App and mode | Original median | New median | Original p95 | New p95 | Old p95 ÷ new | CPU seconds, old → new |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Coven · embedded | [79.20 ms](baseline/base-coven-embedded-minute-300-1.json) | [1.26 ms](optimized/page-coven-embedded-minute-300-1.json) | 114.28 ms | 22.38 ms | 5.11× | 23.17 → 1.31 s |
| Coven · server | [23.53 ms](baseline/base-coven-server-minute-300-1.json) | [1.90 ms](optimized/pagedb-coven-server-minute-300-1.json) | 47.39 ms | 29.71 ms | 1.60× | 8.34 → 1.77 s |
| Fangmates · embedded | [65.75 ms](baseline/base-fangmates-embedded-minute-300-1.json) | [3.26 ms](optimized/page-fangmates-embedded-minute-300-1.json) | 96.76 ms | 14.91 ms | 6.49× | 19.53 → 1.35 s |
| Fangmates · server | [33.79 ms](baseline/base-fangmates-server-minute-300-1.json) | [3.98 ms](optimized/pagedb-fangmates-server-minute-300-1.json) | 48.48 ms | 16.17 ms | 3.00× | 10.18 → 1.63 s |

The measured time starts at the scheduled action and includes the web response and the page following each successful mutation. For server trials we kept the client executable identical and changed only the database process. For embedded trials we rebuilt the application with the new engine. The same trace, warmup, input files and load driver were used for each pair. The records carry their hashes.

These are single pairs on a shared Linux workstation. The old runs preceded the new ones, and we reversed app and mode order for the new minute runs. CPU contention and disk latency varied, so the ratios describe these traces only. They cannot establish a sustained capacity limit or predict speedups for other operations. The driver shared the container's resource budget. All data lived on disk, with swap disabled. Each check reopened the database after an orderly shutdown. The [previous crash study](../qualification-v2/) applies to its own binaries.

## Replaying the original bursts

We scheduled 100 actions in five seconds on each fresh database at 20 actions per second. Higher completion counts and lower latency are better. The table covers the four affected cases with the standard capture binary. Only the final build's p95 is shown here. A fast rejection could distort the latency of an unsuccessful run.

| App and mode | Original, first run | Original, repeat | Snapshot change only | Both changes | Both changes p95 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coven · embedded | [51/100](baseline/base-coven-embedded-burst-100-1.json) | [95/100](baseline/base-coven-embedded-burst-100-1-repeat.json) | [100/100](pinned/pin-coven-embedded-burst-100-1.json) | [100/100](optimized/page-coven-embedded-burst-100-1.json) | 16.54 ms |
| Coven · server | [60/100](baseline/base-coven-server-burst-100-1.json) | [99/100](baseline/base-coven-server-burst-100-1-repeat.json) | [97/100](pinned/pindb-coven-server-burst-100-1.json) | [100/100](optimized/pagedb-coven-server-burst-100-1.json) | 20.73 ms |
| Fangmates · embedded | [54/100](baseline/base-fangmates-embedded-burst-100-1.json) | [100/100](baseline/base-fangmates-embedded-burst-100-1-repeat.json) | [100/100](pinned/pin-fangmates-embedded-burst-100-1.json) | [100/100](optimized/page-fangmates-embedded-burst-100-1.json) | 14.60 ms |
| Fangmates · server | [53/100](baseline/base-fangmates-server-burst-100-1.json) | [100/100](baseline/base-fangmates-server-burst-100-1-repeat.json) | [74/100](pinned/pindb-fangmates-server-burst-100-1.json) | [100/100](optimized/pagedb-fangmates-server-burst-100-1.json) | 15.68 ms |

The [earlier study](../docker-4g-v1/) saw 43 failed actions in these four cases. The same old binaries lost 182 actions in our first reproduction, then six on a later repeat. The machine was busy during the first runs. Timing varied, and a rerun of the old build could also pass. The snapshots-only server attempts occurred under heavier host load than their embedded counterparts. Do not infer the size of one optimization's contribution by subtracting those columns.

All four original reproductions reached five concurrent actions. With both changes the observed maximum fell to one for Coven and two for Fangmates on these traces. This is consistent with requests finishing before the worker pool filled. Every reopened database matched the acknowledged writes, including runs with refused actions. We excluded incomplete histories from the speed comparison.

## What produced the 503s

Each trial ran the actual Vampiric app with two workers. [Vampiric defaults to four in-flight requests](https://github.com/VampiricHQ/web/blob/aeac42496efa2bf0e000918a55ffff6d72b2276d/framework/web/server_limits.blood). When both workers are occupied and the other two slots are taken, the next request can receive HTTP 503 before the application handler starts. The [framework overload test](https://github.com/VampiricHQ/web/blob/aeac42496efa2bf0e000918a55ffff6d72b2276d/framework/probes/server/parallel_tests.blood) reproduces that rejection and recovery.

All 43 failed actions in the [original four bursts](../docker-4g-v1/) were dispatched with five active actions and returned without application timing headers. Those headers normally cover handler errors as well. The driver counts outstanding actions including the one being dispatched. A worker can finish between dispatch and arrival, so the driver count alone cannot identify the rejecting component.

We reproduced the issue in both apps and both modes. In a [separate Coven embedded diagnostic](diagnostic/base-coven-embedded-burst-100-1-diag.json), we counted only 503s with the HTTP worker pool's exact plain response and both database timing headers absent. The [counter](diagnostic/marker.patch) recorded [91 matches](diagnostic/markers.txt), accounting for all 41 rejected first GET attempts plus 50 final failures. No bodies or credentials were logged. We left admission, retry policy, worker count, SQL statements and durability settings unchanged. A sufficiently large burst can still overload the service.

## Why requests occupied the workers

1. Both apps use Blood's `sql.tx` for a page read. The earlier engine cloned the full catalog, including indexes and strings, for each deferred transaction while holding the database mutex. [Deferred snapshots](https://github.com/VampiricHQ/hemocortex/commit/a94f742f36bacc89699ebeed224dfeba1ab73a7c) now borrow the version at BEGIN. A write or savepoint obtains private storage. Concurrent commits cannot silently advance a deferred writer's conflict boundary. A concurrent writer may still need to preserve an old version for a reader.
2. [Coven's contacts](https://github.com/VampiricHQ/coven/blob/7144c139775facdbed5b4227eb338073d9757c7d/benchmark/readers.blood) and [Fangmates' cards](https://github.com/VampiricHQ/fangmates/blob/7b1f66ffbfaf8be6d21642c2a85367036cbddf14/benchmark/overlay/cards.blood) each ask for a small ordered page out of 10,000 members. The general scan evaluated and copied thousands of rows before limiting the result. [Ordered pages](https://github.com/VampiricHQ/hemocortex/commit/8e4941aaa28e315a5ee8b3b8ddea7110126b360c) walk a unique integer index, recheck the filter and stop at the requested window. They require a proof that the complete result before pagination would fit the original limits and that skipped rows cannot raise expression errors. The existing selective seeks still handle narrow ranges and point lookups.

In [regression tests](https://github.com/VampiricHQ/hemocortex/blob/8e4941aaa28e315a5ee8b3b8ddea7110126b360c/engine/ordered_page_tests.blood) with 600 records, the card query visited 67 rows for 64 results with two offset rows and one exclusion. The contacts query visited 61 rows for 60 results. The forced scan returned identical pages. At this stage the engine passed 239 tests in each of the default and native runs, and the adapter passed 14 in each. We did not change the journal format, syncs or the wire protocol.

## What changed during a full minute at 20 actions per second

We kept four in-flight slots and ran the newly packaged [Coven](https://github.com/VampiricHQ/coven/tree/0b374ad87d83824ccec3cd8bbd1488b870e8585a) and [Fangmates](https://github.com/VampiricHQ/fangmates/tree/250f0e04fa9ce337dff00a8a9b6eba1b76b60f1e) applications on the two optimizations above. Each minute covered 1,200 actions. More completed actions are better.

| Run | Embedded | Server |
| --- | ---: | ---: |
| Coven | [1,197](development/locked-coven-embedded-minute-1200-1.json) | [1,197](development/locked-coven-server-minute-1200-1.json) |
| Fangmates | [1,198](development/locked-fangmates-embedded-minute-1200-1.json) | [1,200](development/locked-fangmates-server-minute-1200-1.json) |
| Coven with the additional index change | [1,198](development/list-coven-embedded-minute-1200-1.json) | [1,199](development/listdb-coven-server-minute-1200-1.json) |

Fangmates embedded recorded a 254 ms POST exchange for action 736. Actions 740 and 741 hit the four-slot ceiling. [Repeating that same build](development/locked-fangmates-embedded-minute-1200-1-repeat.json) completed 1,200 without any retries. The [Nightwire](https://github.com/VampiricHQ/nightwire/tree/ce64b0a9f6aee8268ffd633f0b0457f0f8f20a36) control ran a separate five-second burst with [100/100 embedded](development/locked-nightwire-embedded-burst-100-1.json) and [100/100 server](development/locked-nightwire-server-burst-100-1.json). Nightwire already requested read-only snapshots. We make no speedup claim for it.

### The slowest Coven feeds

Coven actions 187 and 383 redirected to pages with 38,449 visible posts. In both modes those pages overlapped publications, and actions 191 and 387 were refused. The engine still copied all the matches to count them and sort the latest 50. A [third engine change](https://github.com/VampiricHQ/hemocortex/commit/a993be2c5b4285a44b0d15cbc3bcae486d74be88) counts matching entries using the boundaries of disjoint index intervals. Only rows near the front of each ordered interval can qualify for the requested page. The ordinary evaluator still handles additional filters, unsupported types, uncertain ties and reduced budgets.

| Action | Embedded before → after | Server before → after |
| --- | ---: | ---: |
| 187 | 229.8 → 12.7 ms | 223.1 → 10.3 ms |
| 383 | 299.4 → 4.6 ms | 246.6 → 3.8 ms |

These are two individual actions selected to diagnose long stalls. They include the POST and the redirected page. The [regression fixture](https://github.com/VampiricHQ/hemocortex/blob/a993be2c5b4285a44b0d15cbc3bcae486d74be88/engine/list_page_tests.blood) recreates the cardinality with two authors and checks the full reference result. The count visits index bounds and the page evaluates 100 candidates. All 243 engine tests passed in both modes after this change.

A slow write can still block later requests. With this third change the embedded POST for action 304 took 299 ms, followed by two refused reads. On the server action 840 took 205 ms and action 844 was refused. These measurements include contention and storage waits. They cannot isolate an individual sync or prove that the same pause occurs on dedicated disks.

## Giving short stalls room to clear

We also tested an explicit runtime setting on the [updated Coven app](https://github.com/VampiricHQ/coven/tree/d2b1247c10d5d44deb67210106771dd9e75028b5) and [Fangmates](https://github.com/VampiricHQ/fangmates/tree/250f0e04fa9ce337dff00a8a9b6eba1b76b60f1e). Both commands used `--workers 2 --max-in-flight 8` on the Vampiric web process. The extra four slots allow more requests to wait during a pause. They can also increase queueing latency. This setting leaves database connections, the write protocol and the HTTP retry rule alone.

Each run offered 1,200 actions over a minute on a fresh 4 GiB container. More completions and lower p95 are better. Peak active is the driver's maximum count of outstanding actions.

| App and mode | Completed | GET retries | Peak active | p95 |
| --- | ---: | ---: | ---: | ---: |
| [Coven · embedded](eight/eight-coven-embedded-minute-1200-1.json) | 1200/1200 | 0 | 3 | 12.63 ms |
| [Coven · server](eight/eight-coven-server-minute-1200-1.json) | 1200/1200 | 0 | 8 | 12.58 ms |
| [Fangmates · embedded](eight/eight-fangmates-embedded-minute-1200-1.json) | 1200/1200 | 0 | 3 | 14.54 ms |
| [Fangmates · server](eight/eight-fangmates-server-minute-1200-1.json) | 1200/1200 | 0 | 2 | 15.66 ms |

All 4,800 actions completed without retries, and the reopened inventories matched. On Coven server, the POST for action 1012 took 361 ms. While it was outstanding, driver concurrency climbed from one to eight. Actions 1016 through 1019 arrived with five through eight active actions and all succeeded. The first action still took 392 ms including its redirect. The additional slots let those requests wait. We did not change the framework default. The eight-slot measurements used packaged builds and ran later on a shared host. The machine was quieter during these checks. Some trials never needed a fifth slot. They do not establish that the queue setting alone fixed the failures. Only the earlier four-slot matched runs support the engine latency ratios.

## Replay the measurements

Use Blood 0.0.24 on Linux x86-64. In a trusted checkout of this revision start in `benchmarks/database/host`. The offline verifier needs no live database. It rebuilds the fixtures, checks response timing and ordering, compares successful mutations with the reopened inventory, and preserves exclusions.

```sh
set -eu
archive=../results/deferred-pages-v1
(cd "$archive" && sha256sum -c SHA256SUMS)
tools=$(mktemp -d)
blood build db_host.main --release --frozen -o "$tools/verify"
while read -r digest name; do
  case "$name" in
    */*.json)
      printf '%s ' "$name"
      "$tools/verify" --audit-container "$archive/$name" "$digest"
      ;;
  esac
done < "$archive/SHA256SUMS"
```

Each report stores nanoseconds. Divide `driver.p50_ns` and `driver.p95_ns` by one million to obtain milliseconds. Calculate the ratio by dividing the original value by the optimized value before rounding. The CPU time for the request window in seconds is `(after.cpu_us - before.cpu_us) / 1000000`. It covers all container processes, including the driver. The memory peak includes provisioning and reopening. An excluded sample that passes replay still cannot support a latency comparison.

## Run new trials

Build the [baseline Docker kit](../../host/DOCKER.md) using the [qualified inputs](../qualification-v2/). Preserve it and set `kit` to its absolute path. The driver is the same [241f403 build](https://github.com/VampiricHQ/vampiric.dev/tree/241f40349bdca54a419d1922d9e1cae06de7a4dc/benchmarks/database/host) throughout, except for two separate diagnostic builds. Apply [the overload marker](diagnostic/marker.patch) or [the eight-slot setting](diagnostic/eight.patch) with `git apply --unidiff-zero` on separate exports of the driver revision before building. Substitute that capture binary in a separate copy of `bin` for its trial. Only the eight-slot build changes admission, and it checks that the app announced the requested limit.

Use Bash for the following commands. For the linked development builds, start with a separate copy of `$kit/apps` and set `apps` to the absolute path of that copy. In each app checkout, run `blood build demo_db.main --release --frozen -o tmp/demo_db` and `blood run benchmark/build/main.blood -- --release`. Copy both executables into that app's `tmp` in the copy. Keep the same assets and empty credentials file. Use `window=burst` with `count=100` for five seconds, or `window=minute` with 300 or 1,200 actions for 60 seconds. Choose `embedded` or `server` and run one case at a time.

```sh
# Choose the app, mode, window and number of actions.
app=coven
mode=embedded
window=minute
count=1200
umask 077
run=$(mktemp -d "$HOME/hemocortex-test.XXXXXXXX")
mkdir "$run"/{data,temp}
echo "$run"
docker --host unix:///var/run/docker.sock run --rm --pull=never \
  --network=none --memory=4g --memory-swap=4g --cpus=2 --cpuset-cpus=0-1 \
  --pids-limit=512 --read-only --cap-drop=ALL --security-opt=no-new-privileges \
  --user "$(id -u):$(id -g)" --workdir /host \
  -v "$kit/bin:/tools:ro" -v "$apps:/apps:ro" -v "$kit/libs:/libs:ro" \
  -v "$kit/native:/native:ro" -v "$kit/mysql-client:/usr/lib/mysql/plugin:ro" \
  -v "$kit/inputs.sha256:/inputs.sha256:ro" -v "$kit/protocol.json:/protocol.json:ro" \
  -v "$run/data:/data:rw" -v "$run/temp:/tmp:rw" \
  -e LD_LIBRARY_PATH=/libs:/native/extra \
  ubuntu@sha256:59ece4bf6b7ecc5850550e13c2703fd252715fa4b0108bddb402651f68274c4c \
  /tools/db_host --container-check "$app" "$mode" large "$window" 1 "$count" 0 \
  > "$run/result.json" 2> "$run/diagnostics.log"
```

Use a new directory for each trial. A nonzero status can mean a recorded exclusion. If the report is empty, keep the diagnostics private and record the missing result. Do not assign it zero latency.

### Recreate the intermediate builds

The first two changes were tested before public dependency updates. We used the original application sources with a local copy of the engine. For embedded runs only `bench_app` needs to change. For server runs keep the original `bench_app` and substitute only `demo_db`. The archive separates each trial by its binary hashes. The packaged applications can produce different executable bytes even with the same engine source.

In disposable exports of the [three original app revisions](../qualification-v2/), copy the `engine`, `client` and `server` directories of [a94f742](https://github.com/VampiricHQ/hemocortex/tree/a94f742f36bacc89699ebeed224dfeba1ab73a7c) for snapshots alone or [8e4941a](https://github.com/VampiricHQ/hemocortex/tree/8e4941aaa28e315a5ee8b3b8ddea7110126b360c) for both optimizations into `vendor/`. Copy `adapter.blood`, `errors.blood`, `transactions.blood`, `values.blood` and `package.blood` from [adapter 6f7f7bc](https://github.com/VampiricHQ/vamp_hemocortex/tree/6f7f7bc57bc3c814ec057a7799df56be6ad95093) into `vendor/adapter/`. Apply the matching [workspace patch](build/) from the app root with `git apply --unidiff-zero /absolute/path/to/APP.patch`. For the additional Coven interval tests use [a993be2](https://github.com/VampiricHQ/hemocortex/tree/a993be2c5b4285a44b0d15cbc3bcae486d74be88) with the same patch. Its server trial uses the client from [Coven 0b374ad](https://github.com/VampiricHQ/coven/tree/0b374ad87d83824ccec3cd8bbd1488b870e8585a). Then build the same two binaries and use a fresh copy of the original app directory for each comparison.
