# Nightwire when the same voter submits twice

[Try Nightwire locally](https://github.com/VampiricHQ/nightwire#run-locally) · [Recovery checks across all three apps](../qualification-v1/) · [Earlier vote comparison](../votes-v1/)

A duplicate vote adds no points. The older Hemocortex server could still copy every table if another connection held a read snapshot at commit. A reader closing that snapshot would then free the copy. This follow-up measures the time to reload the story after the two forms return.

**The story page loaded 6.59× and 5.92× faster on average after simultaneous votes.** The complete action, from scheduled submission to the verified page, was **1.70× and 1.60× faster** in the two comparisons. Only six pairs per trial exercised this case. Across all 600 actions the p95 result was mixed.

![Mean story reload time after simultaneous votes. Shorter is faster. The first pair fell from 5.55 to 0.84 ms and the second from 3.12 to 0.53 ms.](reads.svg)

## Results from 30 December 2026

Each row includes 12 simultaneous votes, 108 solo votes, 420 front pages and 60 replies. The first two columns of timings are means for the 12 simultaneous actions. The two p95 columns cover all 120 votes and all 600 actions respectively. **Lower is better** for every metric below. Ratios use the unrounded measurements.

| Trial and raw evidence | Reload | Complete paired vote | Vote p95 | Overall p95 | CPU time | Peak memory |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Before 1](before-1.json) | 5.546 ms | 19.75 ms | 17.56 ms | 16.21 ms | 4.44 s | 406.7 MiB |
| [After 1](after-1.json) | 0.842 ms | 11.64 ms | 16.33 ms | 15.80 ms | 4.38 s | 404.8 MiB |
| [After 2](after-2.json) | 0.527 ms | 9.34 ms | 16.23 ms | 15.97 ms | 4.32 s | 404.8 MiB |
| [Before 2](before-2.json) | 3.119 ms | 14.93 ms | 16.89 ms | 15.73 ms | 4.23 s | 406.7 MiB |

The [full summary](summary.csv) includes the slower cases. Mean solo vote latency rose from 9.82 to 10.28 ms in the first pair. In the reverse order, overall p95 rose 1.5% and reply p95 rose from 17.83 to 18.48 ms. CPU use also rose slightly in that pair. Both comparisons reduced peak memory by about 2 MiB. All 2,400 actions finished without errors or retries and all four reopens matched 260,174 expected records, with only one effect per duplicate vote.

## What changed

The [new engine](https://github.com/VampiricHQ/hemocortex/commit/bc7a0a4cf82acad02de6f2f0d74998df6f2be4f8) shares the existing catalog only when **every** private edit is an append that added zero rows and none of the tables has an identity column. A skipped insert may still advance an ID. Other changes keep the original snapshot path. Even a duplicate still writes its journal record, waits for the file sync, renames the marker and waits for the directory sync. The reader can use the same catalog across the two sequences only after publication succeeds.

A [controlled experiment](https://github.com/VampiricHQ/hemocortex/tree/main/bench/commits/duplicates) forced the reader to begin either before or after a duplicate commit. The largest reductions were in work outside the two syncs and in releasing the old snapshot. The HTTP runs below include transport and scheduling. They cannot establish which individual GETs held a snapshot during a commit.

## Reading the measurements

Each trial ran the same 600 actions in 60 seconds. The application and standalone database shared one CPU and 512 MiB with swap disabled. The driver ran on another physical core. Before each timed minute we started fresh processes, loaded the large fixture and warmed it with 100 reads. After each trial the runner stopped the processes and verified the stored records on a cold reopen. These trials use an orderly shutdown. The separate [process-crash checks](../qualification-v1/) use SIGKILL. This was a shared workstation. These fixed-rate trials cannot establish capacity, rank databases or change a framework default.

For each of six pairs, two clients submitted the same vote at the same scheduled time. Each received a redirect and loaded the discussion. The [pair log](pairs.csv) records offsets and intervals in nanoseconds. Each winner made 25 database calls including the score update, compared with 24 for the replay. This rule is specific to the [Nightwire benchmark projection](https://github.com/VampiricHQ/nightwire/blob/6389018e1dd8e1dabe64f8e74413cbc033a81923/benchmark/app/projections.blood). Request IDs and the order of responses do not determine which form changed the score.

`get_overlap_peer_post_ns` measures how much of a GET overlapped the other form submission. An overlap alone cannot establish a lock wait. `get_db_min_ns` is the lower bound on time spent in database calls during the GET, including waits and transport. Subtract the entire POST exchange from the combined database-call spans, with a floor of zero. A zero means that bound is inconclusive.

## Check the published files

Use Blood 0.0.24 from this directory. The verifier checks all four raw histories, hashes, build identities, requested arrivals, actual request overlap, HTTP responses, call counts and recovered records before generating either table or chart.

```sh
set -eu
here="$PWD"
pin=ef98c8812193904323e727258d3adb3dc0fb75621a80f4546ab808e997e4d3e0
sha256sum -c SHA256SUMS
cd ../../host
blood test --frozen -k 'duplicate reads'
out=$(mktemp -d)
blood build db_host.main --release --frozen -o "$out/host"
"$out/host" --verify-votes "$here" "$pin" | cmp - "$here/summary.csv"
"$out/host" --duplicate-reads "$here" "$pin" | cmp - "$here/pairs.csv"
"$out/host" --duplicate-chart "$here" "$pin" | cmp - "$here/reads.svg"
```

## Repeat the four trials

Use an idle Linux workstation with the [local host prerequisites](../../host/README.md#run-a-disposable-case), Blood 0.0.24 and disk-backed scratch space. The standalone `hc_server.main` release binary occupies the harness’s `tmp/demo_db` slot in a private clone. It uses the same `serve_file` entry point for both builds. The app and its client stay fixed. CPU 8 and CPU 0 were on separate physical cores. Record any failures before starting another series.

```sh
set -eu
umask 077
work=$(mktemp -d "$HOME/readers.XXXXXXXX")
export TMPDIR="$work"
cd "$work"
git clone https://github.com/VampiricHQ/hemocortex.git engine
git clone https://github.com/VampiricHQ/nightwire.git app
git clone https://github.com/VampiricHQ/vampiric.dev.git site
git -C site checkout --detach 32aee2c2172b7ba8baca4eb289979621f5925fd7
git -C app checkout --detach 6389018e1dd8e1dabe64f8e74413cbc033a81923
mkdir -p app/tmp results
(cd app && blood pkg fetch && blood run benchmark/build/main.blood -- --release)
for build in before after; do
  rev=129a5efde4be6102da9ac1737eb0c5840225c427
  if test "$build" = after; then rev=bc7a0a4cf82acad02de6f2f0d74998df6f2be4f8; fi
  git -C engine checkout --detach "$rev"
  (cd engine && blood build hc_server.main --frozen --release -o "$work/$build")
done
cd site/benchmarks/database/host
blood build db_host.main --frozen --release -o "$work/driver"
sha256sum "$work/driver" "$work/app/tmp/bench_app" "$work/before" "$work/after"
for trial in before-1 after-1 after-2 before-2; do
  cp "$work/${trial%-*}" "$work/app/tmp/demo_db"
  status=0
  taskset -c 8 "$work/driver" --trial micro 0 nightwire "$work/app" server scored 1 600 \
    > "$work/results/$trial.json" 2> "$work/$trial.log" || status=$?
  printf '%s exited %s\n' "$trial" "$status"
done
cd "$work/results"
sha256sum before-1.json after-1.json after-2.json before-2.json > SHA256SUMS
sha256sum SHA256SUMS
```

Use the new digest with the current verifier to analyze your run. Keep its own manifest, even if one of the attempts failed.

| Release executable | SHA-256 |
| --- | --- |
| Driver | `d683090ef654d635bd8a8ad8e9ba29ec2488c5277cf27a9f5ae05a7aede2d0fb` |
| Application with server client | `dfe9f98ac44c30e8f7ce980578cfbb3f19fa3ed2a842efdedd953e1171672ebb` |
| Server before | `8c7a675beaef81fcf7d84490d32c624e35bea295040be5acb1fcd299094e04c0` |
| Server after | `bd304eec7b286d13a1799c2f71030da774e418bac6919480f38619e45f94bc8e` |
