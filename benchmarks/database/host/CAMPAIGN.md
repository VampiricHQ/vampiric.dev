# Reproduce a database campaign

The Blood runner tests the same three Vampiric applications with embedded Hemocortex, standalone Hemocortex, SQLite, PostgreSQL, MySQL and MongoDB. It reserves each measurement before starting it. A verifier reconstructs the pilot search, the order of the six rounds, the application responses, the recovered records and the report from the saved files.

**No complete campaign is published yet.** For measurements available now, see [30 exploratory runs](../results/controls-v1/). To try the apps without a benchmark environment, follow the local guides for [Nightwire](https://github.com/VampiricHQ/nightwire#run-locally), [Coven](https://github.com/VampiricHQ/coven#run-locally) and [Fangmates](https://github.com/VampiricHQ/fangmates#run-locally).

## Prepare a new run

To match the preflight version exactly, see [the PostgreSQL 18.6 setup](POSTGRES.md) and [native MySQL and MongoDB](NATIVE.md).

Use a quiet, isolated Linux machine, Blood 0.0.24 and a disk-backed private directory. Review the [cgroup and CPU requirements](README.md#run-a-disposable-case) and [protocol v3](../protocol.json). A complete plan has 972 one-minute measurements, or at least 16 hours and 12 minutes before pilots, fresh imports, warmups and recovery. Do not use public traffic.

Check `stat -f -c %T "$TMPDIR"` after setting the trial directory. The driver rejects `tmpfs`, `ramfs`, `devtmpfs`, `hugetlbfs` and missing or unknown filesystem types during setup and replay. Verify the backing device yourself for layered mounts. Offline replay checks the recorded trial filesystem, so the archive can live elsewhere.

1. Check the [three-person reference workflows](../README.md) independently. Build the [release binaries and recovery helpers](../profiles/README.md#build-the-applications) for the chosen candidate on clean checkouts. Keep the same application revisions and framework across the six providers. Use a short checkout path for the MySQL socket.
2. Prepare [native MySQL and MongoDB](NATIVE.md) and [PostgreSQL](README.md) in separate private directories. The batch runner expects `$native/postgresql/bin`, `$native/mysql/bin` and `$native/mongodb/bin`. Keep the accompanying libraries, support files and MongoDB inspection tools. PostgreSQL also needs a matching `psql` in its bin directory or at `/usr/bin/psql`. Match the versions in the disposable preflight images, including patch releases. MongoDB runs a private unauthenticated single-member replica on loopback. Allow no other users or workloads on this host.
3. Choose the driver and target CPUs from the actual topology. These examples assume CPU 8 and targets 0 and 1 on three different physical cores. Keep the release driver, preflight helper binaries and database servers unchanged. Run from this directory in Bash. Replace the four absolute paths below.

```sh
set -eo pipefail
umask 077
apps=/work/apps
native=/work/native
tools=/work/tools
export TMPDIR=/work/trials
run=$(mktemp -d "$TMPDIR/campaign.XXXXXXXX")
mkdir "$run/raw" "$run/reference"
touch "$run/journal.jsonl"
driver="$tools/db_host"
blood build db_host.main --release --frozen -o "$driver"
(cd ../harness && blood run --frozen -- --verify | cmp - ../inputs.sha256)
(cd ../harness && blood run --frozen -- --pin-template) > "$run/draft.json"
taskset -c 8 "$driver" --environment 0 "$native" > "$run/environment.json"
```

The environment records CPU placement, filesystem and nine executable hashes. Use the same native root for every batch. The driver records program names without local paths.

| Provider | Server | Required helpers |
| --- | --- | --- |
| PostgreSQL | `postgres` | `initdb`, `pg_controldata`, `psql` |
| MySQL | `mysqld` | `mysql` |
| MongoDB | `mongod` | `init_replica`, `inspect` |

The PostgreSQL client falls back to `/usr/bin/psql` when absent from the native bin directory. A relocated bin directory is fine. Install regular executable files under it. These checks inspect the files and their execute bits. Mount options, permissions for the service user and shared libraries still need a working host. The one-argument `--environment 0` command only prints host metadata. Older host-only archives remain readable for offline verification. New measurements require the full inventory.

Keep `TMPDIR` short enough for the full MySQL socket name, including the generated trial directory and `/my.sock`, to fit in 107 bytes. The host checks the path before committing a trial to the schedule. Avoid colon and semicolon characters in MySQL installation paths and relocated PostgreSQL library directories. MongoDB process checks resolve a symlinked bin directory before comparing the running executable.

### Check the three-member fixtures first

In the same shell, set `candidate` to the absolute path of a clean Hemocortex checkout at the revision selected by all three app locks. Build the [journey runner](https://github.com/VampiricHQ/hemocortex/tree/main/bench/journeys) at `$tools/journeys` with the matching engine and browser dependencies. Build the interactive versions as well as the benchmark binaries in step 1. Use the same release builds throughout. Use the recorded MongoDB helpers for the browser and recovery checks.

```sh
for app in nightwire coven fangmates; do
  (
    cd "$apps/$app"
    blood build "$app.main" --release --frozen -o "tmp/$app"
    blood build mysql_demo.main --release --frozen -o tmp/compare
    blood run mongodb/http/build/main.blood -- --release
    if test "$app" = fangmates; then
      blood run mongodb/http/build/main.blood -- --race --release
    fi
  )
done
export BLOOD_NO_VERDICT_CACHE=1
ref="$run/reference"
"$driver" --reference-builds "$apps" "$tools/journeys" "$native/mongodb/bin/init_replica" "$candidate" > "$ref/builds.json"
"$tools/journeys" --matrix "$apps" "$native/mongodb/bin/init_replica" > "$ref/matrix.csv"
"$tools/journeys" --pairs "$apps" "$native/mongodb/bin/init_replica" > "$ref/pairs.csv"
for app in nightwire coven fangmates; do
  "$tools/journeys" "$app" "$apps/$app" embedded - --workers
done > "$ref/workers.csv"
"$driver" --reference-builds "$apps" "$tools/journeys" "$native/mongodb/bin/init_replica" "$candidate" | cmp - "$ref/builds.json"
```

The build record includes the five native F03 verdicts, app commits, locks and executable digests. The runner uses disposable clones for worker instrumentation. Preserve stdout in the exact order above. The verifier expects 18 keyboard and touch journeys, six simultaneous-like checks and three second-worker checks. Its [accepted reference versions](reference_receipts.blood) apply to these fixtures only. Keep stderr private. The digests establish integrity after sealing. Retain build records to show how each binary was produced.

Run the 100-action recovery checks next.

```sh
"$driver" --profiles "$apps" "$run/preflight" "$native/mongodb/bin/init_replica" "$native/mongodb/bin/inspect"
"$driver" --verify-profiles "$run/preflight"
sha256sum "$driver" "$native/postgresql/bin/postgres" "$native/mysql/bin/mysqld" "$native/mongodb/bin/mongod"
```

Use the same filesystem for the run directory and `raw/`. Publishing a raw sample uses a hard link to a fully written private file. Keep private diagnostic output outside the run. A failed preflight blocks admission. Preserve the failure and start a fresh run after correcting it.

## Pin inputs before measurement

Keep Blood 0.0.24 on `PATH` for live captures. Before the first ticket, `--run-windows` checks all three clean application revisions. Both capture commands check the selected app before each new ticket. The driver asks `blood pkg info --frozen --json` for the Git source and commit of the engine, client, server, `vamp_live` and `vamp_hemocortex`. Match them to the candidate, framework and connector revisions. A Git commit cannot establish a binary digest. Keep build evidence for connector SHA-256 pins and externally built providers. Offline replay uses the saved evidence and needs no application checkout.

Fill `draft.json` using the [revision fields](../README.md#record-pilots-and-reproduce-the-run-order). Use the first field printed by `--verify-profiles` for `preflight_sha256` and the executable digest for `driver_sha256`. Both Hemocortex database revisions must identify the same candidate. Leave the environment, builds and artifact hashes blank. Review the generated environment and record actual build flags before sealing.

```sh
"$driver" --build-template "$run" > "$run/builds.json"
```

The template now fills in the three native server digests for each app from the recorded environment. Leave the file as generated. Sealing rejects a mismatch between the browser and native replica helpers. The host checks all 18 recovery reports and snapshots. It ties each linked database to its application binary and each external service to its executable. It verifies native versions and settings against recovery evidence during the run.

```sh
"$driver" --seal-pins "$run" > "$run/pins.json"
sha256sum "$run/pins.json"
taskset -c 8 "$driver" --check-campaign "$run" "$apps" "$native"
"$driver" --campaign-next "$run"
```

Keep the pin digest independently. In the sealed pins, `preflight_sha256` hashes six LF-terminated lines. They contain `reference-v1`, the quick recovery digest, then the SHA-256 digests of the reference files `builds.json`, `matrix.csv`, `pairs.csv` and `workers.csv` in order. Older archives with only the recovery digest support `--verify-progress` and `--campaign-next`. They cannot accept new samples or produce a final report.

`--check-campaign` verifies the host, driver, clean source revisions, dependency pins and the executables needed by the remaining cases without reserving a trial. The batch runner repeats these checks before its first fresh reservation. Each capture checks the selected app, server and helpers before reserving its ticket and again before accepting the result. Review host isolation separately. Retain compiler flags, the source revisions of vendored packages, container digests and dynamically linked library versions and hashes in the public build notes.

## Run and resume

Each ticket fixes a sequence number, application, profile, provider, phase, round, seed, position, offered count, pins and previous receipt hash. Pilots start at 600 scheduled actions over 60 seconds. Only a valid observed overload can move the upper bound. A memory limit event, uncertain write or missing monitor invalidates the attempt.

```sh
taskset -c 8 "$driver" --run-windows "$run" "$apps" "$native" 1
"$driver" --campaign-next "$run"
taskset -c 8 "$driver" --run-windows "$run" "$apps" "$native" 10000
```

The last argument caps the number of windows to process. The runner stops at the end of the pilots even if capacity remains in the batch. If the next ticket is still a pilot, continue the batch. Once all 54 cases have a bracket or an explicit failure, save the schedule and record its digest independently before the first measured round.

```sh
"$driver" --freeze-campaign "$run" > "$run/frozen.json"
sha256sum "$run/frozen.json"
taskset -c 8 "$driver" --run-windows "$run" "$apps" "$native" 972
"$driver" --campaign-next "$run"
```

A final `null` means there are no tickets left. Check the verdict separately. A partial schedule keeps failed providers' positions vacant. All other providers retain the same rotation. The runner refuses changed schedules, missing evidence during final verification, duplicate receipts and simultaneous batch writers.

### After an interruption

To check a completed prefix before the next pilot, keep its journal hash separately and run `"$driver" --verify-progress "$run" "$JOURNAL_SHA256"`. The verifier checks all raw files, preflight snapshots, tickets and receipts. It refuses an extra pending reservation. It emits no rankings. At the boundary after the last pilot, write the frozen schedule first.

- If a complete raw file exists without its receipt, repeat the batch command. It verifies the saved measurement and appends the receipt without measuring again.
- If only `raw/N.ticket` exists, inspect the local diagnostic. After confirming the previous process stopped, record the actual cause with `"$driver" --record-failure "$run" interrupted` or another [supported code](../harness/campaign.blood). Repeat the batch command. A failure never replaces an existing sample. Record an unsupported provider the same way before launching it.
- A truncated journal line stops verification. Preserve the original archive. Recover from the last complete, independently checked journal prefix in a separate copy, then replay the pending raw capture. Do not delete measurements to repeat a slow window.
- To inspect one window manually, use `--capture-window RUN ABSOLUTE_APP_CHECKOUT [NATIVE_BIN_DIR]` with the pinned CPU and then `--window-receipt RUN`. The latter prints the proposed receipt without advancing. Use the batch command with count 1 to append it under the journal lock.

## Export and verify offline

Keep the final journal digest separately from the evidence, for instance in a signed release record. Use the independently obtained digest on the verifier. From the same host source revision and working directory, with the inputs and preflight archive available, run the following. The output directory must be new. No running database or network is needed.

```sh
sha256sum "$run/journal.jsonl"
# Supply the independently recorded digest as JOURNAL_SHA256.
"$driver" --export-run "$run" "$JOURNAL_SHA256" "$run/report"
"$driver" --verify-run "$run" "$JOURNAL_SHA256" results | cmp - "$run/report/results.json"
```

`--export-run` replays the raw evidence once for all three files. The single-file verifier also accepts `manifest` and `csv`. Both commands return success when the evidence can be reproduced, including runs with explicit failures. Check `gate_failure` and each case before interpreting results.

| Output | Contents |
| --- | --- |
| `manifest.json` | Inputs, builds, environment, provider settings, schedule digest, ticket and sample hashes, failed attempts and failed cases |
| `summary.csv` | Each pilot and each trial in order, with raw counters and rates rounded to nine decimal places. Invalid rates stay blank. |
| `results.json` | Per-action evidence, six-round ranges and exact rates. A fractional value equals `whole + numerator / denominator`. Missing action kinds identify their absent rounds. |

Each valid case now includes `loads` in `common`, `lower`, `upper` order. Each entry has its own `metrics`, `actions` and `omitted_actions`. Use `metrics.offered` to check how many actions were scheduled in the minute. A missing action lists every absent round, including when it was absent from all six. If any upper round had no successful actions, its six-round CPU cost per success is undefined. Invalid cases keep the failure reason and an empty load list. The existing `ranges` field still summarizes capacity at the lower load and costs at the common load. Only those two loads enter the paired comparison. The upper load verifies the bracket.

See the [site publication guide](../../../site/README.md#capacity-study) for the static report and rollback procedure.

At the confirmed lower load, more successful actions per second is better. At common load, shorter latency, lower CPU time per success and lower peak memory are better. Percentiles include late completions. A late response still costs a timeout even if its contents can be verified. An incomplete history cannot establish an overload. A disputed upper bound or an incomplete case suppresses all 36 comparisons. The [protocol](../protocol.json) sets the strict margins. Publishing a result or changing the framework default requires separate review.

The `performance_review` in `results.json` stays `unscored` when evidence is incomplete or invalid. A valid run reports `passed` only for 36 wins. Otherwise `below-target` lists the missed criteria by comparison and round. Each value is an observed count of successes in 60 seconds at the confirmed lower load, a common-load p95 in nanoseconds or a common-load peak in bytes. Every round requires over 5% more successes and over 5% less latency and memory. An exact 5% improvement misses the threshold. The review cannot change a framework default.

For an independently verifiable copy, use the [public bundle commands](BUNDLE.md). They regenerate all three report files and check the evidence on disk. For reproduction, share only reviewed `pins.json`, `builds.json`, `environment.json`, `reference/`, `preflight/`, `journal.jsonl`, `frozen.json`, `raw/`, the three reports and the build notes. Exclude draft files, private diagnostics, temporary staging files, sessions, connection settings and passwords.

## Check a Hemocortex candidate

From this directory, build the Blood 0.0.24 driver and use the digests retained independently for the campaign and the [release manifest](https://github.com/VampiricHQ/hemocortex/tree/main/releases/candidates/). Set `evidence` to the preflight directory or the completed public bundle and `manifest` to the candidate's `manifest.json`. This command runs offline.

```sh
set -eu
mkdir -p tmp
blood build db_host.main --release --frozen -o tmp/db_host
tmp/db_host --review-candidate "$evidence" "$PINS_SHA256" "$JOURNAL_SHA256" "$manifest" "$MANIFEST_SHA256"
```

An incomplete run stays unscored. A completed run requires the full bundle, including replay of all captures and the three regenerated reports. The command checks the engine, adapter, framework, app revisions, common lock, interactive binaries, journey runner and bundled server against the preflight. Use Hemocortex's separate release verifier for the standalone server, consumer and embedded example.

The JSON records how many of the required 36 comparisons were evaluated. A missing baseline or a single missed criterion keeps the recommendation at `stay opt-in`. Inspect `performance_review.unmet` in the verified results for the affected pairs, metrics and rounds. A complete performance pass only permits a separate review of operational evidence and release readiness. The command never changes the framework default. A nonzero exit means the inputs failed verification and no recommendation can be used.

Run `blood test --frozen --engine native -k R04` to exercise the positive and negative controls.
