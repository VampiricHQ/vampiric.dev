# Updating a story score in Nightwire

**Follow-up** · [Repeating the simultaneous votes](../duplicates-v1/) showed that avoiding an unnecessary snapshot copy reduced the average time for a complete paired vote in both comparisons. The results below describe the earlier score update.

**Embedded vote latency improved by factors of 1.92 and 1.94 at p95.** On Hemocortex Server, the same comparisons gave 1.02× and 1.44×. The server still took longer on average when two votes arrived together. These are before-and-after comparisons of two Hemocortex development builds.

## What changed

[Run Nightwire locally](https://github.com/VampiricHQ/nightwire#run-locally) to vote on stories with either Hemocortex build. The demo uses a small dataset. These trials start with 10,000 members, 50,000 stories and 200,000 comments.

The [previous writer](../appends-v1/) saved work on new replies but copied every story when a transaction first updated a score. The [new writer](https://github.com/VampiricHQ/hemocortex/commit/4e07c238b1190094b04fd7dcc5ac42a7da5bd6d0) keeps one private row for that update. It still copies the index orders. A unique lookup must identify a single candidate, the change must affect a secondary index, and the table must be untouched in the current immediate transaction. The [SQL notes](https://github.com/VampiricHQ/hemocortex/blob/4e07c238b1190094b04fd7dcc5ac42a7da5bd6d0/spec/sql.md#statement-rollback-inside-a-transaction) explain when the writer falls back to a full copy.

A new vote and the score change commit together. [Writer tests](https://github.com/VampiricHQ/hemocortex/blob/4e07c238b1190094b04fd7dcc5ac42a7da5bd6d0/engine/writer_point_tests.blood) exercise ties, repeated writes, pinned readers, rollback, failed flushes and reopening. The journal and durability settings stayed the same.

## How to read the results

The app and database shared one CPU, 512 MiB and no swap. We restored the same fixture, warmed it with 100 reads and offered 420 front pages, 120 votes and 60 replies over 60 seconds. We kept the exact same app executable as the server client. Only the database server changed in those tests. The embedded app links the engine, so its executable changed.

Each vote includes a POST, a redirect and the final page. We time from scheduled arrival until the page arrives. The charts include all 120 votes, including 108 solo votes and 12 in simultaneous pairs. Because there are only 12 paired observations, the CSV reports their maximum and mean. The POST and GET means measure the individual HTTP exchanges. Lower times, CPU use and peak memory are better. Timed peaks include file cache.

We ran two sets of eight trials. Within each set, the original builds went first in pair one and last in pair two. The [first attempts](#the-first-eight-attempts) included two exclusions. We then repeated the entire sequence with our builds paused. This was a shared development machine. The results describe latency at ten actions per second. They cannot establish maximum throughput or a ranking against another database. The [capacity campaign](../../host/CAMPAIGN.md) requires isolated pilots and six balanced rounds.

All eight repeat runs completed 600 actions without errors or retries. Each verified the page history and 260,174 records after reopening. Ratios use the original nanoseconds before rounding.

## Embedded Hemocortex

![Embedded vote p95. Shorter bars are faster. Both comparisons were close to twice as fast.](embedded-repeat/latency.svg)

Voting improved from **28.83 to 15.01 ms** at p95, then from **29.00 to 14.92 ms** in reverse order. Both the solo votes and the simultaneous votes improved. The biggest saving was in the submission. The mean solo POST fell from 17.91 to 7.90 ms and from 17.58 to 8.83 ms. The follow-up GET still took under 0.6 ms on average.

| Trial and raw report | Vote p95 | Solo vote p95 | Paired vote mean | All actions p95 | Overall p99 | CPU | Peak |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Before 1](embedded-repeat/before-1.json) | 28.83 ms | 28.22 ms | 20.95 ms | 24.03 ms | 28.83 ms | 5.47 s | 263.7 MiB |
| [After 1](embedded-repeat/after-1.json) | 15.01 ms | 14.86 ms | 11.50 ms | 14.63 ms | 16.82 ms | 4.71 s | 218.7 MiB |
| [After 2](embedded-repeat/after-2.json) | 14.92 ms | 15.19 ms | 7.70 ms | 14.84 ms | 16.67 ms | 4.74 s | 217.9 MiB |
| [Before 2](embedded-repeat/before-2.json) | 29.00 ms | 29.17 ms | 19.81 ms | 23.67 ms | 29.00 ms | 5.44 s | 263.7 MiB |

[Action and phase timings](embedded-repeat/summary.csv) · [Checksums](embedded-repeat/SHA256SUMS)

Peak memory during the measured minute fell by 45 to 46 MiB. The front page was a little slower at p95, up from 12.22 to 13.21 ms and from 12.13 to 13.33 ms. Across all 600 actions, p95 improved by factors of 1.64 and 1.60.

## Hemocortex Server

![Server vote p95. Shorter bars are faster. The two changes were 1.02× and 1.44×.](server-repeat/latency.svg)

Across all actions, p95 improved by factors of **1.42 and 1.40**. Vote p95 barely moved in the first pair and improved by 1.44× in the second. Overall p99 rose from 24.89 to 25.35 ms in pair one. Server memory stayed near 405.5 MiB.

| Trial and raw report | Vote p95 | Solo vote p95 | Paired vote mean | All actions p95 | Overall p99 | CPU | Peak |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Before 1](server-repeat/before-1.json) | 24.89 ms | 24.35 ms | 21.36 ms | 22.30 ms | 24.89 ms | 5.67 s | 405.6 MiB |
| [After 1](server-repeat/after-1.json) | 24.42 ms | 15.68 ms | 22.99 ms | 15.71 ms | 25.35 ms | 4.48 s | 405.5 MiB |
| [After 2](server-repeat/after-2.json) | 16.63 ms | 16.36 ms | 19.11 ms | 15.78 ms | 18.14 ms | 4.51 s | 405.5 MiB |
| [Before 2](server-repeat/before-2.json) | 24.03 ms | 23.97 ms | 17.74 ms | 22.11 ms | 24.16 ms | 5.69 s | 405.5 MiB |

[Action and phase timings](server-repeat/summary.csv) · [Checksums](server-repeat/SHA256SUMS)

The 108 solo votes show a consistent reduction in submission time. Mean POST duration fell from 16.50 to 8.63 ms in pair one and from 16.38 to 9.26 ms in pair two. Their follow-up GETs averaged less than 0.8 ms in every run.

For the 12 simultaneous votes, total latency **increased about 8% on average in both pairs**. The POST got quicker, but the next page took longer. Mean GET time rose from 2.83 to 7.04 ms and from 3.01 to 5.25 ms. There are only six pairs per run. The trace shows where to look next, without identifying a cause. Measure how much time the follow-up reads spend waiting for the other voter to finish.

## The first eight attempts

Other work ran on this workstation during the first set, including native builds. One build shared a physical core with the service for part of the first updated server run. Both sets below have one exclusion each. The replay command refuses to plot either incomplete set. The values show what happened and do not enter the repeat charts.

| Report | Actions passed | Vote p95 | All actions p95 | Overall p99 | Audit |
| --- | ---: | ---: | ---: | ---: | --- |
| [Embedded before 1](embedded/before-1.json) | 600 | 28.93 ms | 24.73 ms | 28.93 ms | [Passed](embedded/before-1.audit.json) |
| [Embedded after 1](embedded/after-1.json) | 600 | 13.81 ms | 15.31 ms | 16.37 ms | [Passed](embedded/after-1.audit.json) |
| [Embedded after 2](embedded/after-2.json) | 599 | 14.17 ms | 16.07 ms | 21.60 ms | [Excluded, HTTP 503](embedded/after-2.audit.json) |
| [Embedded before 2](embedded/before-2.json) | 600 | 26.34 ms | 24.50 ms | 26.34 ms | [Passed](embedded/before-2.audit.json) |
| [Server before 1](server/before-1.json) | 600 | 20.88 ms | 18.85 ms | 20.88 ms | [Passed](server/before-1.audit.json) |
| [Server after 1](server/after-1.json) | 600 | 31.94 ms | 18.24 ms | 31.94 ms | [Passed](server/after-1.audit.json) |
| [Server after 2](server/after-2.json) | 600 | 17.71 ms | 16.95 ms | 21.04 ms | [Passed](server/after-2.audit.json) |
| [Server before 2](server/before-2.json) | 600 | 36.51 ms | 20.43 ms | 36.51 ms | [Excluded, late driver](server/before-2.audit.json) |

The updated server was **slower** on votes in the first pair. The eight slowest votes were all part of simultaneous pairs. In the second pair the generator was up to 10.83 ms late on the original server. The history and recovered inventory passed, but the driver's overload flag excludes that run.

In the second updated embedded run, reply 205 received HTTP 503 in 245 microseconds with no usable database timing. Four other requests were still in flight from the [driver's perspective](https://github.com/VampiricHQ/vampiric.dev/blob/7a2519f4f468c0acea7aefae2df5cff3f76b6437/benchmarks/database/host/report.blood#L7-L26). That is consistent with reaching Nightwire's [four-request limit](https://github.com/VampiricHQ/nightwire/blob/6389018e1dd8e1dabe64f8e74413cbc033a81923/vendor/vamp_web/server_limits.blood#L7-L20). The trace cannot identify which guard returned the 503 or explain the stall.

The [offline test](../../host/vote_archive_tests.blood) reconstructs the confirmed writes independently. Reopening showed exactly 260,173 rows with 59 additional comments, 114 distinct votes and 114 score increments. Each concurrent pair votes on the same story as the same member. The rejected reply was absent. This verifies the final stored data. The failed HTTP action still prevents verification of the complete read history.


## Verify offline

Use Blood 0.0.24 from this directory. The verifier reconstructs the action schedule and page history, checks the recovered state and recomputes the numbers and charts from individual observations. The archive test checks the binary identities across all four sets and rejects repeated files.

```sh
set -eu
here="$PWD"
out=$(mktemp -d)
cd ../../host
blood test --frozen -k 'B04 replay Nightwire votes'
blood build db_host.main --release --frozen -o "$out/verify"
for group in embedded server embedded-repeat server-repeat
do
  case "$group" in
    embedded) pin=1aede64307bd95f95aa4a5a6755cfb7f38bef17b8b55b4aea9715de6d0e0af59 ;;
    server) pin=ae43b0d3860f489fec9c6ead6c2431dc46279fa9e0ef39d60c13feda0ebf29ac ;;
    embedded-repeat) pin=16873d88da0721bb1b5f20a0aec92fc8b18733b8ffcf3e20ce64b66ae72bcbb8 ;;
    server-repeat) pin=149d592f13096bdeac0da6fe6d763c75ddb0c1a0a9a7142d4212eb31f1f99df9 ;;
  esac
  dir="$here/$group"
  (cd "$dir" && sha256sum -c SHA256SUMS)
  case "$group" in
    embedded|server)
      # Fail closed on either incomplete series.
      if "$out/verify" --verify-votes "$dir" "$pin" > /dev/null; then exit 1; fi
      continue ;;
  esac
  "$out/verify" --verify-votes "$dir" "$pin" | cmp - "$dir/summary.csv"
  "$out/verify" --vote-chart "$dir" "$pin" | cmp - "$dir/latency.svg"
done
```

## Repeat the measurements

The [original app](https://github.com/VampiricHQ/nightwire/tree/0f6441421736e5c10593b1f76027cc394ab82e62) uses [c6ab36f](https://github.com/VampiricHQ/hemocortex/tree/c6ab36f80318025cb6f96d6e38ef6435d017fa5d). The [updated app](https://github.com/VampiricHQ/nightwire/tree/6389018e1dd8e1dabe64f8e74413cbc033a81923) pins [4e07c23](https://github.com/VampiricHQ/hemocortex/tree/4e07c238b1190094b04fd7dcc5ac42a7da5bd6d0) through [0bd0f6d](https://github.com/VampiricHQ/vamp_hemocortex/tree/0bd0f6d1a6d94d0f122654284ea63a4e36800289). The initial builds used local Git sources. Rebuilding with the public dependency locks produced byte-identical executables.

| Binary | SHA-256 |
| --- | --- |
| Driver | `a02d47ddc0685eb2f429cdee39cddd3e0cf1ebda4ee2a8ec406bc0b84c527ed3` |
| Original app and common server client | `a93fb80dbf6773552dc63801a69d94e527be1f452849b06562ca13a6ce7f4a07` |
| Updated embedded app | `dfe9f98ac44c30e8f7ce980578cfbb3f19fa3ed2a842efdedd953e1171672ebb` |
| Original server | `3c2320a001a0f5408894481b926d328d7f1419a4ab86647a08c4b8566c22b754` |
| Updated server | `f1905677656385c20dc9b4d41b48bbcf733f935e0c2215e2403d8d7904e5440d` |

Follow the [Linux prerequisites](../../host/README.md#run-a-disposable-case). Use a private disk-backed directory with no special allocator settings. Keep CPU 0 and CPU 8 on separate physical cores or substitute suitable CPUs for your system. Trials 3 and 4 are the separate repeats. The repeat directories number them 1 and 2 again. Keep the workstation free of other work for measurements. This procedure reproduces the binaries and run order. It cannot reproduce background activity.

```sh
set -eu
umask 077
work=$(mktemp -d "$HOME/nightwire.XXXXXXXX")
export TMPDIR="$work"
cd "$work"
git clone https://github.com/VampiricHQ/vampiric.dev.git site
git -C site checkout --detach 7a2519f4f468c0acea7aefae2df5cff3f76b6437
git clone https://github.com/VampiricHQ/nightwire.git before
git -C before worktree add --detach ../after 6389018e1dd8e1dabe64f8e74413cbc033a81923
git -C before checkout --detach 0f6441421736e5c10593b1f76027cc394ab82e62
for app in before after
do
  (cd "$app" && blood pkg fetch && mkdir -p tmp &&
    blood build demo_db.main --frozen --release -o tmp/demo_db &&
    blood run benchmark/build/main.blood -- --release)
done
git -C before worktree add --detach ../server HEAD
mkdir -p server/tmp results
cp before/tmp/bench_app server/tmp/
cp after/tmp/demo_db server/tmp/
cd site/benchmarks/database/host
blood build db_host.main --release --frozen -o "$work/db_host"
for trial in embedded-before-1 server-before-1 embedded-after-1 server-after-1 \
             server-after-2 embedded-after-2 server-before-2 embedded-before-2 \
             embedded-before-3 server-before-3 embedded-after-3 server-after-3 \
             server-after-4 embedded-after-4 server-before-4 embedded-before-4
do
  mode=${trial%%-*}
  app=before
  case "$trial" in
    server-after-*) app=server ;;
    embedded-after-*) app=after ;;
  esac
  status=0
  taskset -c 8 "$work/db_host" --trial micro 0 nightwire "$work/$app" "$mode" scored 1 600 \
    > "$work/results/$trial.json" 2> "$work/$trial.log" || status=$?
  printf '%s exited %s\n' "$trial" "$status"
done
```

Keep all original attempts. Review any failure without a report against the service log using the [fixed-load procedure](../../host/LOAD.md). Never infer an out-of-memory kill from a nonzero exit code alone.
