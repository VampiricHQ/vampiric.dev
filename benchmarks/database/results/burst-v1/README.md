# Why Nightwire missed two requests

**All 600 actions succeeded in each of four runs.** Changing how the server handles a second writer cleared two HTTP failures. With that change held constant, reducing the work per write cut p95 from **46.1 to 25.2 ms** in the first pair and **48.1 to 23.8 ms** in the second.

![Nightwire on Hemocortex server. Shorter is faster. P95 improved 1.83× in the first pair and 2.02× with the order reversed.](latency.svg)

## The fifth request

[Two earlier attempts](../seek-v1/) returned HTTP 503 for a ranking read and a reply. We [traced the old server](diagnosis/trace.patch) to see how long it spent processing each command. The [instrumented run](diagnosis/traced.json) reproduced the same two errors. Requests 434 and 557 arrived with four other requests still in progress. Neither reached the database.

The old launcher used the embedded adapter’s wait policy inside a single database loop. When two voters wanted the writer slot, that loop waited for a slot to open. The writer holding the slot needed the same loop to process its commit. The [command trace](diagnosis/times.csv) shows 14 busy responses taking 120.22–121.43 ms apiece. No other command ran during those waits. The CSV contains monotonic start time in nanoseconds, peer number, request number, operation, outcome and elapsed nanoseconds. It omits SQL and values.

The [new launcher](launcher.patch) opens the journal directly. It returns a busy response immediately so the client can back off while the server continues processing the first writer’s commands. The app still limits concurrency, and each successful commit still waits for durable storage.

## Measuring the second change

Both versions in the chart use the new launcher. The two **direct** runs keep the previous engine. The **optimized** runs also use the [writer changes](https://github.com/VampiricHQ/hemocortex/commit/7ccfb44930301f1f5a12ae958d774cfc13458770). With the writer slot reserved, eligible inserts and updates need rollback copies only for tables they touch. A single change to an eligible ranking key can move its entry in the existing index.

| Execution order | P95 overall | P95 vote | Service CPU time | Peak memory |
| --- | ---: | ---: | ---: | ---: |
| [Direct, first](direct-first.json) | 46.06 ms | 61.95 ms | 9.88 s | 412.9 MiB |
| [Optimized, first](optimized-first.json) | 25.15 ms | 21.33 ms | 5.71 s | 410.2 MiB |
| [Optimized, second](optimized-second.json) | 23.83 ms | 23.83 ms | 6.24 s | 401.1 MiB |
| [Direct, repeat](direct-repeat.json) | 48.07 ms | 51.22 ms | 10.08 s | 402.9 MiB |

[Exact values](summary.csv) include import time separately. CPU time fell 42% and 38%. Peak memory changed little. We calculate the speedup as direct p95 divided by optimized p95 inside each pair. The trace with two failed requests supplies no timing for that calculation.

On December 30, 2026 the app and server shared CPU 0, 512 MiB and no swap on a Linux development machine. The HTTP driver ran on CPU 8. Each run used a fresh store, 10,000 members, 250,000 related records, 100 warmup reads and one minute of identical traffic. Each of 420 ranking reads, 120 votes and 60 replies finished without an HTTP retry. Latency includes waiting from scheduled arrival through redirects to the final page. All four page histories passed, and all 260,174 expected records matched after reopening each store. The builds used the normal allocator settings.

The machine also ran other work, including builds on other cores. These are paired observations at a fixed rate. They cannot establish maximum throughput, a comparison with another database or a production recommendation. One attempted trace lacked the application assets and one attempted final control used the build directory without the app executable. Both failed before readiness. We corrected the paths and kept every run that started measuring requests.

## Verify the evidence

Use Blood 0.0.24 from this directory. The [archive tests](../../host/burst_tests.blood) also check the trace, rejected requests and chart.

```sh
set -eu
sha256sum -c SHA256SUMS
(cd diagnosis && sha256sum -c SHA256SUMS)
archive=$PWD
out=$(mktemp -d)
cd ../../host
blood build db_host.main --release --frozen -o "$out/db_host"
pin=1e0a8ac3c690ef6e095ef96cbbd1ed45151c454903f49ee2dbaea5900060cf77
"$out/db_host" --verify-burst "$archive" "$pin" > "$out/summary.csv"
"$out/db_host" --burst-chart "$archive" "$pin" > "$out/latency.svg"
cmp "$out/summary.csv" "$archive/summary.csv"
cmp "$out/latency.svg" "$archive/latency.svg"
```

## Repeat the experiment

For a regular app, use [Nightwire’s local instructions](https://github.com/VampiricHQ/nightwire#run-locally). The experiment needs the [Linux benchmark prerequisites](../../host/README.md). From `../seek-v1`, follow [the earlier build procedure](../seek-v1/#repeat-with-a-local-build) in Bash **through the build of `"$work/standard"`**, stopping before the allocator patch. That pins the app, driver and local packages. The engine source at `d4f8193` is identical to `d329e18`, which added documentation. Continue in the same shell.

```sh
burst="$archive/../burst-v1"
revision=7ccfb44930301f1f5a12ae958d774cfc13458770
local_app="$work/nightwire/tmp/local"
git -C "$work/nightwire" apply --directory=tmp/local --unidiff-zero -p0 "$burst/launcher.patch"
git -C "$work/hemocortex" show "$revision:server/main.blood" > "$local_app/vendor/server/main.blood"
cd "$local_app"
blood build demo_db.main --release --frozen -o "$work/direct"
git -C "$work/hemocortex" checkout --detach "$revision"
for file in "$work/hemocortex/engine/"*.blood
do
  case "$file" in *_tests.blood) continue ;; esac
  cp "$file" vendor/engine/
done
blood build demo_db.main --release --frozen -o "$work/optimized"
cd "$work/vampiric.dev/benchmarks/database/host"
for name in direct-first optimized-first optimized-second direct-repeat
do
  cp "$work/${name%-*}" "$work/nightwire/tmp/demo_db"
  status=0
  taskset -c 8 "$work/standard" --trial micro 0 nightwire "$work/nightwire" server scored 1 600 \
    > "$work/$name.json" 2> "$work/$name.log" || status=$?
  printf '%s exit %s\n' "$name" "$status"
done
```

To reproduce the diagnosis alone, use a fresh build from the same starting point before the launcher patch. Replace `TRACE_DESTINATION` in [trace.patch](diagnosis/trace.patch) with an absolute path inside the private working directory. Apply it in place of `launcher.patch` and rebuild only `demo_db.main` at `"$work/nightwire/tmp/demo_db"` with the original engine. Run one trial from the host directory so the driver can read `../protocol.json` and `../inputs.sha256`. An HTTP failure is an expected possible outcome. Keep the trace written on shutdown separate from the timed runs.

```sh
cd "$work/vampiric.dev/benchmarks/database/host"
status=0
taskset -c 8 "$work/standard" --trial micro 0 nightwire "$work/nightwire" server scored 1 600 \
  > "$work/traced.json" 2> "$work/traced.log" || status=$?
printf 'diagnosis exit %s\n' "$status"
```
