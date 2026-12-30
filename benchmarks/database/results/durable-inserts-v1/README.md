# How long did a durable POST take?

**December 30, 2026 · exploratory · Linux Docker on Btrfs, 4 GiB, two CPUs, no swap.** Coven and Fangmates submitted the same posts, friendship changes and decisions before and after the [Hemocortex write changes](https://github.com/VampiricHQ/hemocortex/commit/57d2f07c2cd5c5a3f2ccc3b18e2c1541ab379c1b). Each app ran once with an embedded engine and once against a loopback server for each build. The web process used two workers and admitted up to eight concurrent requests. The app, database, driver and monitoring shared the same resource limits.

## Write latency

Lower times are better. Each cell shows the original and optimized time in milliseconds. The last column divides the original median by the new median. Timings cover the HTTP POST through its response. They include application work, database waits and the commit. They exclude the redirected GET. All percentiles use the nearest rank.

| App and mode | POSTs per run | Median | p95 | p99 | Maximum | Median ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Coven · embedded | 240 | 3.16 → 2.82 | 12.82 → 12.51 | 13.29 → 13.36 | 13.79 → 51.80 | 1.12× |
| Coven · server | 240 | 3.32 → 2.65 | 13.08 → 12.44 | 13.78 → 12.62 | 14.59 → 12.67 | 1.25× |
| Fangmates · embedded | 360 | 3.32 → 2.34 | 13.11 → 12.02 | 14.43 → 12.65 | 89.68 → 64.87 | 1.42× |
| Fangmates · server | 360 | 3.46 → 3.08 | 13.13 → 12.94 | 33.25 → 14.03 | 48.12 → 14.21 | 1.12× |

All 9,600 actions completed without a retry, including 2,400 POSTs. The acknowledged changes matched every reopened database. The [driver](../../host/) offered 20 actions per second for one minute after 100 warmup reads against 10,000 members and 250,000 related records. Each test started from a fresh database. Each pair used the same trace, warmup, fixture and driver binary. The server pairs also kept the web executable identical.

Fangmates replays deliberate races between decisions. Which request creates a match can change, and a following page can observe a different valid order. For example, in embedded mode actions 5 and 6 switched which decision created the match. Total database calls on the original and updated builds were 19,200 and 19,206 in embedded mode, and 19,201 and 19,203 on the server. Both schedules passed the race and read-order checks. Within each application all four runs have the same reopened inventory digest.

Shorter median writes do not eliminate long stalls. On Coven embedded the slowest POST rose from 13.79 ms to 51.80 ms even as its median fell. This test cannot distinguish scheduling delays from storage waits. In a [separate original-server sample](diagnostic/), 40.31 ms of a 40.62 ms commit elapsed in the two sync calls. We kept both waits and the original publication order.

## Check the evidence

Open any count to see that run's original report. Higher completion counts are better. The last column includes all actions and their redirected pages, so its p95 differs from POST latency.

| App and mode | Original actions | Updated actions | Retries, original → updated | All-action p95, ms |
| --- | ---: | ---: | ---: | ---: |
| Coven · embedded | [1200/1200](before/coven-embedded.json) | [1200/1200](after/coven-embedded.json) | 0 → 0 | 12.65 → 12.61 |
| Coven · server | [1200/1200](before/coven-server.json) | [1200/1200](after/coven-server.json) | 0 → 0 | 6.03 → 12.71 |
| Fangmates · embedded | [1200/1200](before/fangmates-embedded.json) | [1200/1200](after/fangmates-embedded.json) | 0 → 0 | 14.87 → 14.65 |
| Fangmates · server | [1200/1200](before/fangmates-server.json) | [1200/1200](after/fangmates-server.json) | 0 → 0 | 16.96 → 15.03 |

| App | Source before | Source after |
| --- | --- | --- |
| Coven | [Original](https://github.com/VampiricHQ/coven/tree/8a3ed887483048e639b558cfdf4ebc7b88413c32) | [Optimized](https://github.com/VampiricHQ/coven/tree/55dd55347c168556815b07e1bd127b8af6549b8a) |
| Fangmates | [Original](https://github.com/VampiricHQ/fangmates/tree/8ee2fdf240664379c158ec792cb680fb4261863a) | [Optimized](https://github.com/VampiricHQ/fangmates/tree/5882fe4adf89a0b555205e3795114f862f5c0441) |

The original Coven app used [a993be2](https://github.com/VampiricHQ/hemocortex/tree/a993be2c5b4285a44b0d15cbc3bcae486d74be88). Fangmates used [8e4941a](https://github.com/VampiricHQ/hemocortex/tree/8e4941aaa28e315a5ee8b3b8ddea7110126b360c), which predates a separate Coven feed optimization. Both now use [57d2f07](https://github.com/VampiricHQ/hemocortex/tree/57d2f07c2cd5c5a3f2ccc3b18e2c1541ab379c1b) and [adapter 49da3d6](https://github.com/VampiricHQ/vamp_hemocortex/tree/49da3d69707b06c85a46912ca8c8596645a805b1). The journal, acknowledgement and sync rules are unchanged.

### Why the combined Coven server p95 rose

For Coven server, p95 across all actions rose from 6.03 to 12.71 ms in the first pair. The latency of the 1,140th action in sorted order sets p95. The number of actions above 10 ms increased from 57 to 63. That crossed the 60-action boundary. Both the median and p99 of all actions fell. Even the p95 of each individual action type fell, including publishing a post with its redirect (14.28 to 13.49 ms) and a friendship change with its redirect (14.29 to 13.86 ms). The aggregate percentile is sensitive to how many writes fall in the slower group.

We followed up with another pair in reverse order. It uses the same executables, inputs and admission settings. These two runs are reported separately from the four original pairs.

| Build | Completed | Retries | Over 10 ms | All actions p95, ms | POST median, ms | POST p95, ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Optimized](diagnostic/repeat-after-coven-server.json) | 1200 / 1200 | 0 | 91 | 13.06 | 3.23 | 12.94 |
| [Original](diagnostic/repeat-before-coven-server.json) | 1200 / 1200 | 0 | 89 | 13.68 | 3.58 | 13.78 |

All 2,400 follow-up actions finished with no retries and the same reopened inventory. The combined p95 increase did not repeat. POST median and p95 improved in both pairs, while the slowest POST in the repeat rose from 18.31 to 26.98 ms. Neither pair establishes a worst-case latency bound.

Use this expression with each server report to check the count and the combined percentile in nanoseconds.

```sh
bjq -c '[.driver.observations[] | (.finished_ns-.due_ns)] | sort |
  {n:length,p95:.[(length*0.95|ceil)-1],over:([.[]|select(.>10000000)]|length)}' \
  after/coven-server.json
```

## Attempts and exclusions

The first updated Fangmates server capture was interrupted. Its local output was empty and provides no measurements. The container was still exiting when the next [Coven embedded trial](diagnostic/overlap-coven-embedded.json) started. That trial completed all 1,200 actions and passed the inventory check, but we excluded it because its setup shared CPUs with the previous container. A second Fangmates server attempt ended before timing because the monitor could not confirm the database memory charge. It produced no result. We kept the same admission checks and used fresh storage for both repeats. The retained order was original Coven server, original Fangmates embedded, updated Coven server, original Fangmates server, updated Fangmates embedded, updated Coven embedded, original Coven embedded and updated Fangmates server. The [separate instrumented run](diagnostic/) identified the cost of each sync in a slow commit.

## Replay and reproduce

The public [Docker instructions](../../host/DOCKER.md) describe the required Linux host and Blood 0.0.24 toolchain. The [previous investigation](../deferred-pages-v1/#run-new-trials) includes the full Docker command and [eight-slot driver patch](../deferred-pages-v1/diagnostic/eight.patch). The [separate diagnostic](diagnostic/) records statement and sync timings. Its instrumented server is excluded from the performance comparison.

To verify the recorded trials on a trusted checkout, start in `benchmarks/database/host`. No database service is required. Use a build directory on an executable volume.

```sh
set -eu
archive=../results/durable-inserts-v1
(cd "$archive" && sha256sum -c SHA256SUMS)
d=$(mktemp -d "$HOME/insert-check.XXXXXXXX")
blood build db_host.main --release --frozen -o "$d/verify"
while read -r hash name; do
  case "$name" in
    */*.json) "$d/verify" --audit-container "$archive/$name" "$hash" ;;
  esac
done < "$archive/SHA256SUMS"
```

Recompute the write statistics from a single result with `bjq`. The values are the number of acknowledged writes and the median, p95, p99 and maximum elapsed time in nanoseconds. Divide times by one million for milliseconds. Ratios use unrounded times. Only compare complete histories that passed inventory verification.

```sh
bjq -c '[.driver.observations[] | select(.post_disposition=="acknowledged") |
  (.post_finished_ns-.post_started_ns)] | sort |
  [length, .[(length*0.5|ceil)-1], .[(length*0.95|ceil)-1], .[(length*0.99|ceil)-1], max]' \
  "$archive/after/coven-server.json"
```

To collect new trials, use separate copies of the three app directories and the same eight-slot driver in all of them. The standalone server comparison uses the original `bench_app` for both trials, replacing only `tmp/demo_db`. The embedded comparison replaces `tmp/bench_app`, which contains the engine. Build from the linked app revisions using `blood build demo_db.main --release --frozen -o tmp/demo_db` and `blood run benchmark/build/main.blood -- --release`. Keep the same fixture, assets, empty credentials file and verification tools. Use `large minute 1 1200 0` after the app and mode arguments to `--container-check`.

The four initial comparisons each had one trial per build. Those runs were sequential, with the original build going first in three pairs. The workstation was shared and some compilation and tests ran on other CPUs. Disk waits, CPU contention and background load varied across runs. Use the [six paired engine rounds](https://github.com/VampiricHQ/hemocortex/tree/57d2f07c2cd5c5a3f2ccc3b18e2c1541ab379c1b/bench/commits/inserts) to examine the isolated changes. These HTTP observations do not establish a maximum request rate.
