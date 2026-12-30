# Posting a reply on Nightwire with 512 MiB

**Embedded Hemocortex finished twice where the earlier build ran out of memory twice.** In server mode, reply p95 fell from 32.00 to 16.07 ms in the first pair and from 28.47 to 16.88 ms in the second. Those are 1.99× and 1.69× speedups for the reply journey. Votes took longer in both pairs.

[Run Nightwire locally](https://github.com/VampiricHQ/nightwire#run-locally) to try posting stories, voting and replying. The demo uses a small database on your own computer. The measurements below use a larger, generated board with 10,000 members, 50,000 stories and 200,000 existing comments.

## What changed in the writer

A new reply adds a record to a large table. The previous writer copied every existing record the first time a transaction inserted into the table. The [updated writer](https://github.com/VampiricHQ/hemocortex/commit/c6ab36f80318025cb6f96d6e38ef6435d017fa5d) keeps new rows and private index and schema state between statements. It reuses the original records while holding the database mutex and restores the committed view before unlocking. The same path handles standalone inserts.

This helps appends. Updating a score can still require a table copy. Index storage grows with the table, the writer can move pending rows repeatedly in long transactions and a reader pinned to the previous version can still require a full snapshot. The journal, flushes and acknowledgment rules are unchanged. See [isolation and failure tests](https://github.com/VampiricHQ/hemocortex/blob/c6ab36f80318025cb6f96d6e38ef6435d017fa5d/engine/writer_suffix_tests.blood).

## Embedded Hemocortex

Each service got one CPU, 512 MiB of memory and no swap. The two HTTP workers and embedded database shared the limit. **Lower time and memory are better.** Each completed run verified all 600 actions, the page history and 260,174 records after reopening.

| Trial and report | Successes | Median | P95 | P99 | Timed peak |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Before 1](embedded/direct-first.json) | Out of memory | — | — | — | — |
| [After 1](embedded/optimized-first.json) | 600 | 9.88 ms | 19.65 ms | 26.60 ms | 263.7 MiB |
| [After 2](embedded/optimized-second.json) | 600 | 9.78 ms | 19.76 ms | 26.09 ms | 264.5 MiB |
| [Before 2](embedded/direct-repeat.json) | Out of memory | — | — | — | — |

The service manager recorded an out-of-memory kill after 21.977 and 25.839 seconds respectively. Each had reached a lifetime peak of 512 MiB. The two labels are operator observations. Neither attempt returned a complete report. Lifetime peaks include setup, so we do not divide them by the updated build's timed peaks. There is no embedded latency ratio. [Embedded evidence checksums](embedded/SHA256SUMS).

## Hemocortex Server

The same application executable and client served all four runs. Only the standalone database executable changed. The app and server shared the same total limits as the embedded runs.

![Reply p95 fell by factors of 1.99 and 1.69. Shorter bars are faster.](server/replies.svg)

Each reply included a POST, a redirect and a GET. The largest change occurred before the server acknowledged the POST. Its mean duration fell from 22.50 to 8.59 ms in pair one and from 20.96 to 8.96 ms in pair two. The final GET averaged 0.64 to 0.82 ms across all four runs. These means exclude the initial scheduling delay. The p95 figures include the entire journey from scheduled arrival to the final response.

| Trial and report | All actions p95 | Front page p95 | Vote p95 | Reply p95 | P99 overall | CPU | Timed peak |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Before 1](server/direct-first.json) | 26.22 ms | 14.23 ms | 23.55 ms | 32.00 ms | 32.69 ms | 6.23 s | 401.3 MiB |
| [After 1](server/optimized-first.json) | 19.22 ms | 13.71 ms | 24.35 ms | 16.07 ms | 24.35 ms | 5.45 s | 403.9 MiB |
| [After 2](server/optimized-second.json) | 19.64 ms | 15.52 ms | 35.95 ms | 16.88 ms | 35.95 ms | 6.12 s | 405.5 MiB |
| [Before 2](server/direct-repeat.json) | 23.35 ms | 12.28 ms | 20.65 ms | 28.47 ms | 27.68 ms | 6.01 s | 401.1 MiB |

![Whole-application p95 fell by factors of 1.36 and 1.19. Shorter bars are faster.](server/overall.svg)

The second pair highlights a tradeoff. Vote p95 increased from 20.65 to 35.95 ms and overall p99 rose from 27.68 to 35.95 ms. Timed memory also increased slightly in both pairs. Two pairs on a shared workstation cannot establish the cause of the voting regression. Profile the indexed score update separately before changing that path. [Recomputed CSV](server/summary.csv) · [Server checksums](server/SHA256SUMS).

## How to interpret these runs

We used the same 60-second schedule for every run, with 420 front pages, 120 votes and 60 replies. We restored the same fixture before each attempt and warmed it with 100 reads. The timed service memory peak includes file cache. All six completed runs had zero errors or retries and matched the recovered records. The two failed runs remain in the archive. We ran embedded before, server before, embedded after and server after, then repeated those four in reverse order. Pair two uses the updated build first.

The comparisons are exploratory. Other work, including builds, ran on the machine. Fixed arrivals measure latency at ten actions per second. They do not establish sustained capacity or a ranking against other databases. The [full campaign](../../host/CAMPAIGN.md) requires isolated pilots and six balanced rounds. Use [these public application guides](../../README.md#live-checks) for the other apps.

## Verify offline

Use Blood 0.0.24. Start in this directory of the current checkout. The verifier reconstructs scheduled actions and pages, checks recovered records and binds the server pairs to one client, host, driver, fixture, warmup and schedule. It recalculates POST and GET means and both charts. The test also checks the embedded reports and failure labels. Replaying the files cannot prove an operator's kernel diagnosis.

```sh
set -eu
here="$PWD"
out=$(mktemp -d)
(cd embedded && sha256sum -c SHA256SUMS)
(cd server && sha256sum -c SHA256SUMS)
pin=3bee9416d6320ec31eb6d74c5daf612a094d2c9a9447efdf7ab59634eace4c54
cd ../../host
blood test --frozen -k 'B04 replay Nightwire insert'
blood build db_host.main --release --frozen -o "$out/verify"
"$out/verify" --verify-replies "$here/server" "$pin" | cmp - "$here/server/summary.csv"
"$out/verify" --reply-chart "$here/server" "$pin" | cmp - "$here/server/replies.svg"
"$out/verify" --burst-chart "$here/server" "$pin" | cmp - "$here/server/overall.svg"
```

## Repeat the measurements

The [baseline app](https://github.com/VampiricHQ/nightwire/tree/42d1bd8a99a823cc358d4e3099756a27701f4daf) pins [47d6855](https://github.com/VampiricHQ/hemocortex/tree/47d6855763a04501d8493e249f5d8acf44bd2662). The [new app](https://github.com/VampiricHQ/nightwire/tree/0f6441421736e5c10593b1f76027cc394ab82e62) pins [c6ab36f](https://github.com/VampiricHQ/hemocortex/tree/c6ab36f80318025cb6f96d6e38ef6435d017fa5d) through [ada3499](https://github.com/VampiricHQ/vamp_hemocortex/tree/ada3499db74c8b028ca622f4bca032dea3ce245b). We first built the candidate using local Git sources, then verified byte-identical app and server binaries with the published package locks. The measured service never used a special allocator setting.

| Binary | SHA-256 |
| --- | --- |
| Driver | `1d8fb00308f4fb7f6def8f3859871cc8997f92178857de19ccb40c53d6287f95` |
| Original app and common server client | `10ebc2400c654d7b3413bbbae2dff99b4654677329290c9625bcf6cb57aa6753` |
| Updated embedded app | `a93fb80dbf6773552dc63801a69d94e527be1f452849b06562ca13a6ce7f4a07` |
| Original server | `14a165d40c44a88621a01d5180a32077ecf24d311a5cdf0edd168f484ef909bc` |
| Updated server | `3c2320a001a0f5408894481b926d328d7f1419a4ab86647a08c4b8566c22b754` |

Use the [Linux prerequisites](../../host/README.md#run-a-disposable-case), a private disk-backed directory and separate physical cores for driver and service. The captured runs used CPU 8 and CPU 0 respectively. Use the earlier driver for these measurements to keep its 16-client pool fixed.

```sh
set -eu
umask 077
work=$(mktemp -d "$HOME/nightwire.XXXXXXXX")
export TMPDIR="$work"
cd "$work"
git clone https://github.com/VampiricHQ/vampiric.dev.git site
git -C site checkout --detach c68ba14e6a2cc9d73b45558660070d8bcc03a20e
git clone https://github.com/VampiricHQ/nightwire.git before
git -C before worktree add --detach ../after 0f6441421736e5c10593b1f76027cc394ab82e62
git -C before checkout --detach 42d1bd8a99a823cc358d4e3099756a27701f4daf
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
             server-after-2 embedded-after-2 server-before-2 embedded-before-2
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
