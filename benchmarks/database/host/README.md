# Linux trial host and HTTP controls

To model a small server on a shared workstation, use the [4 GiB Docker exercise](DOCKER.md). It limits the whole application, database and HTTP generator to two CPUs without swap. The [local results](../results/docker-4g-v1/) retain excluded cases and remain separate from the capacity study.

For crash recovery on the 100-member fixtures use [the six-provider preflight](../profiles/README.md). Its commands run independently of the resource controls below. The earlier SQLite controls used the standard Blood connector. The preflight loads native SQLite with full synchronization.

This Blood 0.0.24 package exercises resource enforcement and admission timing for the [database study](../README.md). All the controls on this page have `exploratory: true`. [Review the per-action data](../results/controls-v1/) or [collect a new campaign](CAMPAIGN.md). The one-second controls use private demo records. They cannot be scored against [protocol v3](../protocol.json).

## Run a disposable case

Use a quiet Linux x86-64 host with cgroup v2, a functioning systemd user manager, delegated CPU and memory controllers, a writable per-descriptor `memory.peak`, procfs and sysfs. The runner uses `/usr/bin/systemd-run`, `/usr/bin/stat` and `/usr/bin/du`. Build the [release application and database wrapper](../smoke/README.md#prepare-the-applications) first. Use trusted release binaries in their original checkout with their public assets. The CLI accepts a local checkout and local storage mode. It never accepts a remote database, URL, port or session.

From this directory, build the host and run a case. Substitute the absolute Nightwire checkout path. Inspect local CPU topology first. These examples reserve physical core 2 for the driver and use logical CPU 0 for the app. Some machines number sibling threads consecutively. Choose a different pair if needed. Set `TMPDIR` to a writable directory on the filesystem under study. A RAM-backed directory can only exercise process controls.

```sh
blood check --frozen
blood lint --frozen
blood test --frozen
blood test --frozen --engine native
lscpu --extended=CPU,CORE,SOCKET,ONLINE
build=$(mktemp -d)
blood build db_host.main --frozen --release -o "$build/db_host"
export TMPDIR="$PWD"
app=/work/nightwire
taskset -c 2 "$build/db_host" --probe micro 0 nightwire "$app" server
taskset -c 2 "$build/db_host" --probe micro 0 nightwire "$app" server --driver "$build/db_host"
```

The first invocation checks readiness, session creation and a returning visitor. The second launches the specified executable as a separate HTTP driver. The same binary implements both ends. Change the application name and matching root together. Choose `nightwire`, `coven` or `fangmates`, and `server`, `embedded` or `sqlite`. The server mode launches the checkout's `tmp/demo_db` process on an ephemeral loopback port. The two in-process modes have no database helper. Every case prepares fresh data and launches `tmp/APP` with two workers on an ephemeral loopback port.

| Profile | Target affinity beginning at N | CPU quota | Memory bytes | Swap bytes |
| --- | --- | --- | --- | --- |
| micro | N | 100% | 536,870,912 | 0 |
| small-vps | N | 100% | 1,073,741,824 | 0 |
| standard-vps | N and N+1 | 200% | 4,294,967,296 | 0 |

Run this failure control separately. Expect exit 1 and `memory.max missing or incorrect`. It deliberately omits the service memory limit. The worker checks the kernel settings before creating the trial data directory or starting any app or database process.

```sh
taskset -c 2 "$build/db_host" --missing-limit micro 0 nightwire "$app" server
```

The runner returns 0 for a completed control with no admission or memory violations, 1 on refusal or failed evidence, and 2 for invalid command shape. A failed request can still produce a diagnostic JSON sample. Preserve the exit code and stderr as well. A missing sample is never zero usage.

## What the host checks

1. [The host](main.blood) starts a unique `systemd-run --user --pipe --wait --collect` service for one trial. The service owns a supervisor, the application, its threads and any database helper. The driver stays outside. The supervisor creates a fresh mode-0700 directory under the host's temporary directory. No existing database or service is stopped. Normal shutdown waits for the owned children. EOF, cancellation and a 90-second service lifetime bound the control. Only the transient service uses these properties.
2. [The worker](service.blood) reads the actual CPU quota, memory maximum, swap limit and current swap charge. It rejects tighter ancestor CPU or memory ceilings. It checks service membership, the reported database PID and the file signature. Unknown processes and descendant cgroups fail the control. Kernel CPU quota and inherited scheduler affinity apply together. [Affinity checks](limits.blood) read every trial thread's CPU mask and compare package/core topology to the driver. This works without a delegated cpuset controller. Affinity is sampled at phase boundaries and does not reserve the host against other workloads.
3. In server mode the supervisor resets a private peak counter before the database starts. Before launching the app it requires a higher group peak, positive database private dirty pages from `smaps_rollup` and both PIDs in the same cgroup. This witnesses a live auxiliary process in the group's accounting. Kernel cgroup charges, shared mappings and process private pages have different accounting rules. The change in peak cannot be attributed exclusively to the database.
4. [The sampler](metrics.blood) opens a separate `memory.peak` descriptor at the measurement boundary, resets it and reads through that same descriptor. It retains preexisting resident and file-cache charges while excluding earlier peaks. `before` and `after` hold cumulative CPU microseconds, throttled microseconds, current memory, anonymous and file charges and memory events. Top-level `cpu_us` is the difference in `usage_usec`. Peak bytes cover the entire service, including the idle supervisor. Any high, max, OOM or kill event observed in either cumulative snapshot invalidates the control.
5. Directory sizes include database files, heads and logs. `disk_live_bytes` and `disk_final_bytes` are apparent directory bytes while running and after clean shutdown. `disk_allocated_bytes` is allocated storage after shutdown. Directory metadata, filesystem allocation and compression can affect these numbers. The temporary directory is removed after the sample.

## Driver boundary

A trusted external Blood executable passed to `--driver` receives only `--control` in argv. The host sends a single JSON line containing app, temporary service name, app PID and ephemeral port over stdin. The [bundled driver](driver.blood) checks the service belongs to its parent and the PID belongs to that cgroup. Requests go only to IPv4 loopback. The driver owns its cookies and anti-forgery fields and never emits them in observations.

| Direction | Line | Meaning |
| --- | --- | --- |
| Driver to host | `WARM` | Private sessions, setup forms and 100 sequential GETs passed |
| Host to driver | `GO` | The host reset peak memory and captured its opening counters |
| Driver to host | `DONE` | The arrival window ended and all actions completed or timed out |
| Host to driver | `VERIFY` | Closing counters captured. Now inspect application state |
| Driver to host | [Report](driver.blood) as one JSON line | Ten observations in ID order plus postcondition status. The host rechecks IDs, kinds, deadlines and retry restrictions and recalculates admission counts |

The supplied implementation supports the fixed `private-control-v1` schema. A 25 ms scheduling lead inside the resource interval allows workers to start before slot zero. Ten independent tasks use absolute monotonic deadlines 100 ms apart. Two Nightwire votes share one slot and leave the next empty. A dispatch more than 10 ms late invalidates the control. Each observation records its due, dispatch and final completion offsets in nanoseconds, the number active at dispatch, final status and retries. Status zero denotes a transport or response-validation failure. The two-second deadline includes lag, redirects and one permitted GET retry after HTTP 503. A write with uncertain outcome is never automatically retried. The status and counters describe logical actions, including failures and late completions.

[The controls](plans.blood) use real form tokens, cookies and redirects. They keep their own fixed order and differ from the scored traces.

- Nightwire switches to Sol and creates a root comment during setup. It schedules seven ranked reads, two competing votes on story 42 over separate connections in the same private session and one reply. It checks one vote and one reply afterward.
- Coven schedules seven feeds, one direct post read, one friendship removal and one publication in Mira's private world. It checks the new post and the invitation control after removal.
- Fangmates prepares a private matched conversation and three fresh private decks. It schedules six discovery reads, three decisions and a conversation read. It checks each decision advanced the deck and the prepared chat remains accessible.

## Drive the imported workloads

Use the release host built above from this directory. The host shares a Blood workspace with the offline generator. It checks the protocol and input hashes before it creates a service. The application needs its separate benchmark build. These builds are for disposable loopback trials only. Keep them out of production and public demo deployments.

The application checkouts document the fixture loaders and their differences from the public demos in [Nightwire](https://github.com/VampiricHQ/nightwire/tree/main/benchmark), [Coven](https://github.com/VampiricHQ/coven/tree/main/benchmark) and [Fangmates](https://github.com/VampiricHQ/fangmates/tree/main/benchmark).

Both `--exercise` and `--trial` use the [native SQLite build](../sqlite/) for the SQLite configuration. Build it before running either fixture size. The worker checks that the running process loads libsqlite3. The connector checks WAL and FULL synchronization on each connection. Retain the executable digest and compare it with the preflight before interpreting results. Earlier archived controls still used Blood's built-in SQLite connector.

```sh
app=/work/nightwire
(cd "$app" && blood run benchmark/build/main.blood -- --release)
(cd ../sqlite && blood run build/main.blood -- "$app")
(cd "$app" && blood build demo_db.main --frozen --release -o tmp/demo_db)
taskset -c 2 "$build/db_host" --exercise micro 0 nightwire "$app" embedded quick 1 100
taskset -c 2 "$build/db_host" --exercise micro 0 nightwire "$app" sqlite quick 1 100
taskset -c 2 "$build/db_host" --trial small-vps 0 nightwire "$app" server quick 1 100
taskset -c 2 "$build/db_host" --trial standard-vps 0 nightwire "$app" postgres quick 1 100 /usr/lib/postgresql/18/bin
```

The last arguments select the mode, fixture (`quick` or `scored`), paired round (1 through 6) and total offered actions. Quick accepts up to 2,000 actions and scored up to 10,000,000. A cut through a simultaneous pair in any paired round is refused. Large offers require sufficient memory outside the service to materialize the trace, forms and observations. The driver does no capacity search. The five-second `--exercise` control compresses the arrival schedule. Only `--trial` uses a full 60 seconds. Neither command proves eligibility for a performance comparison.

For `postgres`, substitute the absolute PostgreSQL 18 binary directory containing `initdb`, `postgres` and `pg_controldata`. A new cluster uses data checksums, fsync, synchronous commit and full page writes. It listens on a fresh IPv4 loopback port with a random password. The host checks the postmaster's PID file, accounts for its backend processes and verifies clean shutdown. Configuration, password and session files are private and outside the measured data directory. PostgreSQL logs and WAL stay inside it.

For `mysql` and `mongodb`, follow the [native server setup](NATIVE.md). These modes require their own benchmark executables and a final absolute binary directory. They run inside the same transient service as the web workers. All three external providers require `/usr/bin/setpriv`.

The runner checks the fresh schema migration count and an idempotent second prepare, imports the CSV and checks two distinct cookie lanes per actor. It discards the roster file before using authenticated pages to obtain form proofs. The 100 warmup reads run serially and must match the initial fixture before measurement. The scheduled requests start again at ID 1. Each request gets a fresh connection. The final GET following a write belongs to that action. The driver follows only the destination specified by the action and permits at most one immediate retry of a GET after HTTP 503. A failed mutation is never replayed automatically.

The [driver pool](../harness/driver.blood) allows one timeout of arrivals in the scheduled minute, plus a paired arrival and a handoff. Its size is `ceil(offered / 30) + 2`, clamped to 16–64 clients and at most the number of actions. For example, 600 actions use 22 clients and 4,800 use 64. The short exercises use the same rule for their action count. Blood 0.0.24 can schedule at most 64 independent runs in one worker group. The driver requires two additional carriers for coordination and monitoring. The clock starts once all clients and the monitor are ready. Older controls used a fixed pool of 16.

Driver tasks claim actions in order and wait for their absolute deadlines. Each action has two seconds from its assigned slot, including dispatch lag and retries. A late completion stays in the distribution. The host counts overlapping requests at dispatch. New paired writes must overlap between the start of each POST send and its reply or transport failure. An overlapping follow-up GET alone cannot satisfy this test. The archived controls predate these timestamps and retain their original whole-request check. A driver lag over 10 ms invalidates the run, including when all 64 clients are occupied. The service budget, process inventory, CPU placement and driver thread affinity are checked before and after the run and sampled about every 100 ms during it. This is periodic sampling. A short-lived change between samples can escape detection.

At [ten actions per second](TRAFFIC.md), the driver checked 1,200 actions across Nightwire and Fangmates. Coven lost 171 actions. See the paired experiments on [Nightwire score changes](RANK.md) and [Coven feed reads](COVEN.md) for the raw reports, replay commands and chart generators.

### Read the report

The command writes one JSON object per completed run. Preserve output even on a nonzero exit. A setup failure prints a diagnostic and exits without a measurement. The report contains no session cookies or form proofs.

- `processes` separates database startup, schema preparation, import and app startup from the measured workload.
- `driver` records trace, fixture, warmup, protocol and executable SHA-256 digests, request counts, lag, retries, failures, timeouts and nearest-rank latency percentiles. Offered actions per second equal `offered * 1000000000 / window_ns`. Use `successes` for completed throughput.
- `observations` records each scheduled action once in ID order. Subtract `due_ns` from `finished_ns` for user-visible latency. The independent `db_ns` value sums elapsed time across the app's outer SQL calls, including waits, redirects and retries. Missing instrumentation is counted. Do not interpret these values as server CPU time.
- `cpu_us` and `peak_bytes` cover the service, including helpers and charged file cache. `disk_live_bytes` and `disk_final_bytes` cover the entire data directory before and after shutdown. `memory_events_clear` reports limit events. Startup and warmup use the same enforced limits.
- `driver.valid` checks the HTTP and scheduling control, with zero tolerated errors. `records.matched` separately checks persisted rows after restart. `driver.state_checked` requires a matching restart audit and a permitted order for all pages and writes. Earlier reports without page evidence retain `false`. See [read verification](VIEWS.md) for the scope and limits. The top-level `exploratory` flag remains true even for a valid 60-second run on the larger fixture.

### Verify page contents

The driver samples `read_started_ns` and `read_finished_ns` around the last GET attempt and keeps the final response time ahead of HTML parsing. A retry still consumes the original deadline. Each successful action carries a compact `page` projection. The report includes ordered `warm_views` and a `read_order` that the offline reader checks against both HTTP intervals and the final record digest. An ambiguous or missing history produces a nonzero exit and a `state_error`. An excluded action stays in the report.

### Check records after shutdown

Both imported commands record `post_status`, `post_disposition` and the POST start and end offsets independently of `follow_started_ns`, `follow_status` and the final action status. A valid 303 confirms a write even if the browser never receives its next page. A Nightwire reply also has to identify its new comment. A failed follow-up remains an HTTP failure.

| POST result | Expected effect in storage |
| --- | --- |
| Valid redirect | The write must survive. A duplicate vote still contributes just one point. |
| Never sent, or HTTP 400, 403, 404, 409 or 422 | No change from this request. |
| Transport loss after starting the send, or HTTP 503 | Either the whole effect or none. The action still failed. |
| Malformed redirect or other unexpected response | Reject the audit. |

After the service has stopped and the last resource sample is complete, [the verifier](records.blood) checks the export executable against the measured binary digest. It reopens either Hemocortex file in process, or reads the SQLite store using the same native connector. PostgreSQL also requires `/usr/bin/setpriv` for parent-death handling. The verifier checks the clean cluster identifier and server binary, restarts on a fresh loopback port with read-only transactions by default and checks clean shutdown again. Credentials stay in private temporary files and process memory.

The [common checks](../harness/timed_writes.blood) require a complete set of receipts for the scheduled prefix. The driver regenerates the expected records from the frozen seed and write outcomes. [Nightwire](../harness/timed_nightwire.blood) checks vote keys, totals and reply IDs. A persisted vote with two lost replies and no acknowledgement leaves the race unresolved. [Coven](../harness/timed_coven.blood) checks invitation direction, post authors, audience and dense post IDs. [Fangmates](../harness/timed_fangmates.blood) checks each directed decision and requires a single match when both likes survive. A recovered key can resolve a lost reply. All other business fields must agree independently.

The report contains inventories, canonical digests and discrepancy counts. Exported rows, cookies, passwords and child diagnostics stay out of it. An unmatched or unavailable audit preserves the sample and exits nonzero. Keep these orderly restarts separate from the [crash tests](../profiles/README.md).

Run the opt-in PostgreSQL test with the Fangmates benchmark executable already built. It checks a failed export, successful reopen and rejection of a changed cluster identity.

```sh
DB_HOST_TEST_PG_BIN=/usr/lib/postgresql/18/bin DB_HOST_TEST_FANGMATES=/work/fangmates \
  blood test --frozen --engine native postgres_tests.blood
```

## Operational evidence and limits

On a local Linux user manager with Btrfs, release probes ran the three apps against all three local modes. Nightwire used micro, Coven small-vps and Fangmates standard-vps. A complete nine-case control pass verified the HTTP workflows, clean shutdown, observed database memory participation, and separate driver affinity. Omitting `MemoryMax` or selecting a driver on a target's sibling hardware thread returned exit 1. The [unit tests](host_tests.blood) simulate an absent controller, tighter ancestor, moved database PID, extra process, wrong worker affinity, charged swap and memory events. The [driver tests](driver_tests.blood) include an ephemeral delayed HTTP responder that returns 503 then 200, and negative admission and timing cases.

Repeated controls also exposed failures. One of two simultaneous Nightwire votes sometimes returned 503 in standalone mode even though the final board showed one vote. The public response does not distinguish a busy writer from a missing commit reply. The driver retained the error and withheld a retry. Separate runs on this shared host exceeded the 10 ms dispatch allowance. A later passing control does not erase those failures.

A follow-up used Nightwire 5700542 with the [adapter f175c3f](https://github.com/VampiricHQ/vamp_hemocortex/tree/f175c3fa4f2c3822078fd2b5d78f9cb93a18f634) and [engine e4fe600](https://github.com/VampiricHQ/hemocortex/tree/e4fe600bb4f5ba5352139a03119ab190c109e952) pinned for this build. The adapter waits once after an explicit immediate-lock refusal before issuing any application statement. Ten standalone micro controls each completed all ten actions, including both overlapping votes, and verified final state. The fourth control was invalid because the maximum dispatch lag was 13,804,963 ns. This sample cannot establish that contention failures are eliminated.

The [imported workload checks](CONTROLS.md) cover both Hemocortex modes, SQLite, PostgreSQL, [MySQL and MongoDB](NATIVE.md). The [new controls](VIEWS.md) check read visibility for all six configurations. Scored measurements still need a quiet machine and a frozen campaign. Orderly reopen cannot establish hardware durability. Keep these observations separate from scored trials.
