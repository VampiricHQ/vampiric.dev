# Coven before and after indexed IN lookups

Coven needs to find the newest 50 posts by a viewer and their friends and count all the posts they can read. On the [first large run](TRAFFIC.md), the first feed request spent 138 of 139 ms in the database. As concurrent requests accumulated, the service began returning HTTP 503. The original [feed queries](https://github.com/VampiricHQ/coven/blob/4de5e1f557db204a906fd860269b2b488734e866/benchmark/readers.blood#L62-L79) asked for `world = ? AND author IN (...)`. The original planner scanned 230,000 posts twice per feed and scanned 10,000 members to resolve names.

The [planner change](https://github.com/VampiricHQ/hemocortex/commit/dfe9aea2cf833214a91a395a983b0d53ac8d9966) searches the index once per distinct non-null integer, then restores row order and checks the entire filter. The bound is 16 list entries. A request for a specific post can still use a single primary key. The [reference scan tests](https://github.com/VampiricHQ/hemocortex/blob/dfe9aea2cf833214a91a395a983b0d53ac8d9966/engine/in_seek_tests.blood) check privacy, ordering, duplicate authors, limits and errors. These lookups add comparisons and sorting for nonselective lists. The scan path remains available.

## Results

We repeated the same 600 actions twice per build on December 30, 2026. Each pair ran both builds. Pair two reversed the order. The app, driver, fixture, warmup, server settings, worker count and durability policy stayed the same. The service received one logical CPU, 1 GiB and zero swap on a shared Linux development host. Each timed minute offered 10 actions a second. Times start at the scheduled arrival and include redirects and retries.

![Successful actions against 600 offered. Longer is better. Both original runs dropped requests. Both updated runs completed all 600.](coven-seek.svg)

| Run in order | Successful actions | HTTP 503 | Retries | P95 | CPU time | Peak memory | Reopened rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [before-1](coven-seek/before-1.json) (excluded) | 439 | 161 | 123 | 731.2 ms | 59.63 s | 398.0 MiB | 260,082 |
| [after-1](coven-seek/after-1.json) | 600 | 0 | 0 | 71.7 ms | 16.67 s | 402.8 MiB | 260,120 |
| [after-2](coven-seek/after-2.json) | 600 | 0 | 0 | 70.7 ms | 16.63 s | 306.4 MiB | 260,120 |
| [before-2](coven-seek/before-2.json) (excluded) | 433 | 167 | 125 | 740.8 ms | 59.51 s | 398.6 MiB | 260,078 |

At the same offered load, **1.37× and 1.39× as many actions succeeded**. Service CPU time fell by about 72% in both pairs. Peak memory rose by 4.8 MiB in pair one and fell by 92.2 MiB in pair two. Two pairs cannot establish a memory saving.

The updated server returned every page with zero retries in both runs. In each one, the verifier found a legal order for 720 transactions, including 60 friendship requests and 60 publications. Both clean restarts produced exactly the same record digest.

The original runs **stay excluded**. Their rows match the changes acknowledged by HTTP 303. Neither run can establish what every viewer saw. P95 includes errors. A latency ratio between these builds would compare different amounts of completed work. The completion counts describe the offered load only. They do not measure peak throughput.

## Verify the data and graph

Run from this directory using Blood 0.0.24. The checksum covers the filename, LF and report bytes for each trial in execution order. The [reader](coven_seek.blood) checks the schedule, versions of the executables, environment, timing, page evidence and records. The [renderer](coven_chart.blood) uses the verified completion counts.

```sh
pin=5f587a851d9204b52d751f1788ad65aad0780b078f4459249bbcda6f6939ee9a
blood run --frozen -- --verify-coven coven-seek "$pin"
blood run --frozen -- --coven-chart coven-seek "$pin" | cmp - coven-seek.svg
```

## Repeat the experiment

Use private checkouts of the [app and driver](TRAFFIC.md#repeat-on-a-disposable-host), the [original engine](https://github.com/VampiricHQ/hemocortex/tree/48061ea1c093711bf18f6a655eebf1228811920e) and the [updated engine](https://github.com/VampiricHQ/hemocortex/tree/dfe9aea2cf833214a91a395a983b0d53ac8d9966). Keep all listeners on loopback. Reverting to the original server for a clean trial only requires changing the server binary. No schema, storage or app changes were involved.

```sh
set -eu
umask 077
root=/absolute/path/to/checkouts
work=$(mktemp -d "$root/run.XXXXXXXX")
app="$root/coven"
host="$root/vampiric.dev/benchmarks/database/host"
(cd "$app" && blood run benchmark/build/main.blood -- --release)
(cd "$host" && blood build db_host.main --frozen --release -o "$work/db_host")
for side in before after
do
  mkdir "$work/$side"
  git -C "$app" archive HEAD | tar -x -C "$work/$side"
  mkdir -p "$work/$side/tmp"
  cp "$app/tmp/bench_app" "$work/$side/tmp/"
  (cd "$root/$side" && blood build hc_server.main --frozen --release -o "$work/$side/tmp/demo_db")
done
cd "$host"
export TMPDIR="$work"
for name in before-1 after-1 after-2 before-2
do
  status=0
  taskset -c 8 "$work/db_host" --trial small-vps 0 coven "$work/${name%-*}" server scored 1 600 \
    > "$work/$name.json" 2> "$work/$name.err" || status=$?
  echo "$status" > "$work/$name.exit"
done
```

Preserve all attempts, exit codes and diagnostics. The published checksum identifies only the original evidence.
