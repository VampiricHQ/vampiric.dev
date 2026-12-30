# Why did a Nightwire vote revisit 200,000 comments?

With the updated Hemocortex server, 95 of every 100 scheduled Nightwire actions finished in about **95 ms** or less. The original build took **135 to 137 ms** at the same percentile. That is **30–31% less waiting time** at p95 across two pairs. Each trial completed 100 of 100 scheduled actions with zero retries. All four stores reopened with the same 260,029 records, including 19 votes, 19 points and 200,010 comments.

![Hemocortex server on Nightwire. Shorter bars mean lower p95 latency. The two pairs improved by 1.42× and 1.45×.](rank.svg)

| Trial in execution order | All actions p95 | Votes p50 | Votes p95 | Service CPU time | Peak memory |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Pair 1 before](rank/before-1.json) | 135.1 ms | 132.6 ms | 193.2 ms | 6.465 s | 525.6 MiB |
| [Pair 1 after](rank/after-1.json) | 95.2 ms | 92.8 ms | 154.2 ms | 5.710 s | 535.7 MiB |
| [Pair 2 after](rank/after-2.json) | 94.5 ms | 93.5 ms | 152.8 ms | 5.653 s | 525.6 MiB |
| [Pair 2 before](rank/before-2.json) | 137.2 ms | 134.1 ms | 200.4 ms | 6.515 s | 525.5 MiB |

Shorter times and lower memory use are better. CPU time fell by 11.7% and 13.2%. Peak memory rose by 10.0 MiB in the first pair and 0.1 MiB in the second. Two pairs on one host cannot establish whether the peak change will persist. We make no claim of a memory saving.

## What changed in Hemocortex

Nightwire orders stories by space, points and story ID. A vote increments the points. The sort index must change, but no comment references a point total. The original UPDATE path treated a change to any indexed column as a possible change to a referenced key. On the large fixture it revisited roughly 200,000 comments.

[The engine change](https://github.com/VampiricHQ/hemocortex/commit/cb540dfff563cb4caca6b082c422175879309aeb) keeps the index refresh. It checks references whenever an assignment touches a primary key, any unique index or a local foreign key. This conservative test includes multi-column and self-referential keys. The [regression tests](https://github.com/VampiricHQ/hemocortex/blob/cb540dfff563cb4caca6b082c422175879309aeb/engine/update_reference_tests.blood) exercise multirow updates, rejected parent and child changes, a transaction and a real reopen. The journal, sync calls and acknowledgement rules did not change.

## What we measured

The driver scheduled 70 ranked reads, 20 votes and 10 replies over 60 seconds. Two votes cast by the same member on the same story had to overlap. Each run used 100 untimed warmup reads and a fresh copy of the round-one large fixture with 10,000 members, 50,000 stories and 200,000 comments. Import, startup, warmup and offline export are outside the timed interval.

The Nightwire executable and Hemocortex server shared one CPU core and 1 GiB with swap disabled. The same app executable, host executable, driver CPU, storage volume and schedule were used for all four runs. We ran both builds on the same shared Linux development machine and reversed their order in pair two. Each observation starts at its scheduled arrival and ends with the final response. A write includes the redirect and page read. Latencies use the nearest-rank method. With 100 actions, p95 is the 95th shortest duration. With 20 votes, p50 is the tenth shortest vote duration.

The [earlier 314 ms measurement](CONTROLS.md#large-fixture-restart-checks) used the app's bundled launcher at another time. Both sides of this comparison use the same standalone `hc_server.main` entry point, installed in the benchmark checkout at `tmp/demo_db`. The earlier figure is outside the paired comparison. During setup, a partial checkout containing only public assets and executables exited before readiness. That attempt produced no measurement. We restored the full Nightwire source tree, verified it on the quick fixture and started the four runs from scratch.

The measurements establish the final application records and client responses observed in these runs. They do not establish power-loss safety, correctness of every concurrent read or maximum throughput. Each build saw the same number of actions. A latency ratio cannot be interpreted as extra requests per second.

## Recalculate from the raw samples

The [offline reader](archives.blood) checks file hashes in execution order, regenerates the fixture and schedule and recalculates each report. It verifies that the host, app and each server executable stayed consistent across the pairs and that the two server hashes differ. The chart uses the unrounded p95 measurements. Its [Blood renderer](rank_chart.blood) draws both pairs on a shared axis that begins at zero.

```sh
pin=6ed54fad29bcadce71dff5739ba40922dfbf99c5b8cc37f1bd07ebe68bf0ddff
blood run --frozen -- --verify-rank rank "$pin"
blood run --frozen -- --rank-chart rank "$pin" > /tmp/nightwire-rank.svg
```

## Repeat with fresh data

Use a private writable workspace on the test filesystem. Follow the [Linux host setup](README.md#run-a-disposable-case). The recorded host used btrfs with the driver on logical CPU 8 and the service on CPU 0. Obtain clean copies of [Nightwire](https://github.com/VampiricHQ/nightwire/tree/df40a3a77ac3363772fce9509fae560ace95cfe4), [the trial host](https://github.com/VampiricHQ/vampiric.dev/tree/d58d57a6719e61d103f1960ea4911ad7220b2690/benchmarks/database/host) and Hemocortex [before](https://github.com/VampiricHQ/hemocortex/tree/f6ae625772899fcb2774df93ef469bd776bab6c2) and [after](https://github.com/VampiricHQ/hemocortex/tree/cb540dfff563cb4caca6b082c422175879309aeb) the change. Use Blood 0.0.24 and dedicated checkouts. The following commands assume these four source trees have the names shown under `$root`.

```sh
set -eu
umask 077
root=/absolute/path/to/experiment
work=$(mktemp -d "$root/run.XXXXXXXX")
app="$root/nightwire"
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
  taskset -c 8 "$work/db_host" --trial small-vps 0 nightwire "$work/${name%-*}" server scored 1 100 \
    > "$work/$name.json" 2> "$work/$name.err" || status=$?
  echo "$status" > "$work/$name.exit"
done
```

Inspect exit codes, failure diagnostics and inventories before interpreting any timing. Retain failed trials and keep private paths out of public artifacts. The original digest verifies the published bytes only. New runs have different PIDs and timings.
