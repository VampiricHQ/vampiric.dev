# Database benchmark inputs and offline checks

The [offline harness](harness/) generates deterministic Blood 0.0.24 inputs for Nightwire, Coven and Fangmates. It has no network or process capability. This directory contains no scored measurements. The separate packages below exercise running services.

**[Protocol v3](protocol.json)** freezes the B01 workload, application routes, run order, resource limits, durability criteria and scoring rules. It supersedes draft 2, which used proposed routes and could split a simultaneous pair at the common load. A change to the workload or scoring requires a new version and a fresh comparison. Keep exploratory trials separate.

Start with the [F03 reference cases](https://github.com/VampiricHQ/hemocortex/blob/main/spec/workloads.md) and [outcome rules](https://github.com/VampiricHQ/hemocortex/blob/main/spec/outcomes.md) on fresh three-member fixtures. These use seed 1, with all starting records at Unix second 1735689600. Check both orders of the reciprocal likes, replays, rollback and missing-reply reconciliation. Then check all 18 application and provider pairs with the larger quick fixtures below. Neither preflight contributes to scores.

## Live checks

- [Replay the simultaneous Nightwire votes](results/duplicates-v1/). A reader can keep its snapshot when a duplicate insert leaves the database unchanged. Mean reloads improved by factors of 6.59 and 5.92. Complete paired votes improved by factors of 1.70 and 1.60. Overall p95 was mixed.

- [Run a local example](https://hemocortex.com/) using [Nightwire](https://github.com/VampiricHQ/nightwire#run-locally), [Coven](https://github.com/VampiricHQ/coven#run-locally) or [Fangmates](https://github.com/VampiricHQ/fangmates#run-locally). Each README walks through setup on your own machine.

- [Check the three app revisions used by the local walkthroughs](results/qualification-v2/). All 18 browser journeys and all 18 process-crash checks passed after the change to reader snapshots. Each app also passed a second-worker check. Compare the [previous check](results/qualification-v1/) to see the earlier builds. Neither archive contains scored trials.

- [Replay the Nightwire vote comparison](results/votes-v1/). The indexed score update made vote p95 1.92–1.94× faster embedded and 1.02–1.44× faster on the server in eight repeat runs. Simultaneous server votes were slower on average. The archive includes the first eight attempts and both exclusions.

- [Replay the Nightwire insert comparison](results/appends-v1/). The updated embedded engine completed two 600-action runs where both earlier attempts ran out of memory. Server reply p95 improved by factors of 1.99 and 1.69. Votes were slower in both pairs.

- [Check the load generator](results/client-pool-v1/) with 16 and 64 clients. Two local controls and a simulated high-overlap trace distinguish late dispatch from slow service responses.

- [Replay the MySQL memory investigation](results/mysql-v1/). All three apps completed 600 actions each on 512 MiB with Performance Schema disabled. The original out-of-memory attempts remain in the archive. These separate runs cannot be used to rank databases.

- [Explore 30 archived windows](results/controls-v1/) with 102 action breakdowns. The five exclusions remain visible. For a new study, use [the campaign runner](host/CAMPAIGN.md) to record database tools and resume interrupted work. [Package the evidence](host/BUNDLE.md) to reproduce all three reports offline.

- [Compare six Nightwire configurations at 512 MiB](results/writer-v1/). Hemocortex Server, SQLite, PostgreSQL and MongoDB completed 600 actions and verified all 260,174 records. Embedded Hemocortex and MySQL hit the limit. The archive includes a separate allocator experiment and all 18 small recovery checks. [Run the same fixed load](host/LOAD.md) locally.

- [Compare Coven and Fangmates at 512 MiB](results/communities-v1/). Both Hemocortex modes completed 600 actions in each app and verified every row after reopening. SQLite and PostgreSQL had the shortest p95 in their groups. The archive includes all 12 attempts and commands to reproduce both charts offline.

- [Replay the Fangmates join change](results/joins-v1/). Looking up a visitor before joining the room improved p95 by 1.57–1.63× on the server and 1.63–1.64× embedded. All eight trials verified the page history and 260,186 records after reopening. The archive separates ordinary decisions from simultaneous likes.

- [Review the previous six Nightwire runs](results/snapshots-v1/). SQLite and PostgreSQL passed. The chart explains the four exclusions.

- [Trace two HTTP failures and replay four complete Nightwire runs](results/burst-v1/). After fixing writer contention, each server trial finished 600 actions without HTTP retries and verified 260,174 records after reopening. Reducing the work per write made p95 1.83× and 2.02× faster in two pairs at the same offered rate.

- [Check the development build with indexed ranking](results/seek-v1/). With one glibc arena, embedded Hemocortex completed all 600 Nightwire actions and reopened 260,174 rows. Both server attempts missed two requests. These separate experiments preserve the earlier comparison.

- [Replay the first three Nightwire pilots](results/rehearsal-v1/) from earlier application builds. All 18 recovery checks passed. The 512 MiB limit excluded both Hemocortex attempts on that revision. SQLite completed its initial offer. These pilots establish no ranking.

- The [recovery checks](profiles/README.md) compare the first 100 quick actions on all six providers for each application. The driver exercises real HTTP sessions, stops processes with SIGKILL, opens the recovered store and checks each logical record. The durable SQLite path uses [native SQLite](sqlite/README.md). These checks have no performance scores.

- The [Linux trial host](host/README.md#drive-the-imported-workloads) imports the frozen fixtures for all three applications and drives authenticated HTTP requests against embedded Hemocortex, standalone Hemocortex, native SQLite, PostgreSQL 18, MySQL 8.4 and MongoDB 8.0. The app and database share one resource budget. The driver records each scheduled action, including failures, and separate database timings. [Response replay](host/VIEWS.md) checks visible content, order and the records left after restart. All results are exploratory.

- The [HTTP runner](smoke/README.md) exercises the three release builds on SQLite, embedded Hemocortex and standalone Hemocortex. An optional PostgreSQL 18 configuration adds three cases. Every case checks saved state across an app restart.
- The [MySQL preflight](mysql/README.md) exercises relational constraints, rollback, reconnect and interrupted migrations on MySQL 8.4.13.
- The [MongoDB preflight](mongodb/README.md) exercises ordered reads, guarded updates and a two-client matching race. The disposable MongoDB 8.0 replica set also checks majority acknowledgement and journaling, bounded client reuse, unique indexes and multi-document rollback.

The [Hemocortex functional runner](https://github.com/VampiricHQ/hemocortex/tree/19c2e35ec08f5a5d766d01972a8395913bea327d/bench/journeys) exercised all 18 private app and database combinations, including the native MySQL and MongoDB builds. It also ran a three-visitor matching race on each configuration and checked three embedded worker handoffs. These local tests use fictional fixtures. The resource-controlled performance study requires its own inputs and measurements.

## Reproduce the inputs

From this directory, run the following with Blood 0.0.24.

```sh
cd harness
blood check --frozen
blood lint --frozen
blood test --frozen
blood test --frozen --engine native
blood run --frozen -- --verify
blood run --frozen -- --matrix
blood run --frozen -- --fixture nightwire quick
blood run --frozen -- --trace fangmates quick
blood run --frozen -- --trace coven scored 2 1730
blood run --frozen -- --warmup coven scored 1730
blood run --frozen -- --pilot nightwire 0 0
```

Run every command from [harness](harness/) after the initial directory change. Output goes to stdout. The harness creates no result files. Every command checks the SHA-256 of the protocol. `--verify` generates the matrix and all six fixtures, first default trace blocks and warmups twice. It rejects differing digests, then compares the list with [inputs.sha256](inputs.sha256). The filenames label exact generator output bytes including the final LF. A run manifest must also pin each full trace prefix actually used.

`--fixture APP SIZE` emits CSV. `--trace APP SIZE [BLOCKS [SEED]]` emits one JSON object per action. Choose `nightwire`, `coven` or `fangmates`. The default is one block with seed 1729. Acceptable seeds run from 1 through 2147483646. The seed argument changes the trace only. The six paired rounds use 1729 through 1734. Use other seeds for exploration.

| Size | Fictional adults per app | Related records per app | Maximum blocks | Use |
| --- | ---: | ---: | ---: | --- |
| quick | 100 | 1,000 | 20 | Correctness checks |
| scored | 10,000 | 250,000 | 100,000 | Planned isolated trials |

The block limits keep new relationship and decision pairs disjoint from the starting data. The [fixture generator](harness/fixtures.blood) uses seed 1729. Mira (11, age 31), Sol (22, age 29) and Ren (33, age 34) share every fourth generated story, comment or post. The named stories and post 42 have fixed authors. IDs are public logical IDs scoped by entity. Read the files as UTF-8 CSV. Story 42 and Sol's first date contain quoted commas. `created_s` starts at Unix second 1735689600 UTC and advances by one per row. A zero target means no target.

| App | Quick related records | Scored related records | Starting state |
| --- | --- | --- | --- |
| Nightwire | 200 stories and 800 comments | 50,000 stories and 200,000 comments | Zero votes. Stories 7 and 42 rank first. Four root comments per story. |
| Coven | 200 friendships and 800 posts | 20,000 friendships and 230,000 posts | All posts friends-only. Mira invited Sol. Ren and Mira are friends. Only the invitation to Sol is pending. |
| Fangmates | 900 decisions and 100 matches | 240,000 decisions and 10,000 matches | Each member and cyclic successor have reciprocal likes and one unblocked match. Other seeded decisions are passes. No messages. |

| Entity | Actor and target | Value and detail |
| --- | --- | --- |
| member | Both zero | Fictional name and age in years |
| story | Author and zero | Title and URL |
| comment | Author and story | Body and parent ID, zero for roots |
| friendship | Requester and recipient | State and empty field |
| post | Author and zero | Body and visibility |
| decision | Member and reviewed profile | Like or pass and empty field |
| match | Lower and higher member IDs | Two empty fields |

Map root parent zero to null with depth zero. Normalize friendship keys by sorting the pair while retaining the requester. Fangmates member rows also supply `home`, `bio`, `interest` and `first_date`. Those four columns are empty on other Fangmates rows. Import matches after the reciprocal likes. Mira and Sol initially have no decisions between them. Recovery with a precommitted like requires a separate copy.

## Replay contract

Each [trace](harness/trace.blood) uses one-based `id`, zero-based `slot`, member `actor`, action `kind`, logical `target`, HTTP `method`, `path` and a business `value`. The logical `created_s` starts one second after the last fixture row and advances by slot, independently of the measured clock. An action is identified by trial and ID. Reuse its complete payload on a permitted retry.

Before warming up, provision valid browser sessions for the actors sharing a single isolated trial board, world or room. Preserve cookies and fetch the real session field from rendered forms. Each POST sends the same origin and URL-encoded session field followed by `&` and the emitted `form` when nonempty. Never archive those session values. A GET must return 200 and correct content. A POST must return a 303 to `follow`, then a successful local GET. Include the redirect in the same action. Validate a reply's new comment anchor before dropping the fragment for HTTP. The completing reciprocal like uses `if_matched` instead.

| App and live cookie | Session field | Reads | Writes |
| --- | --- | --- | --- |
| [Nightwire](https://github.com/VampiricHQ/nightwire/blob/main/app/controllers/stories.blood) · `nw` | `proof` | `/page/{page}` | `/stories/{story}/vote` needs only proof. `/stories/{story}/comments` takes the target root as `parent` and the reply `body`. Both follow the story. |
| [Coven](https://github.com/VampiricHQ/coven/blob/main/app/controllers/posts.blood) · `coven_session` | `token` | `/` or `/posts/{post}` as the post's author | `/friends/{recipient}` takes `action=invite`. `/posts` takes the new friends-only `body`. Both follow `/`. |
| [Fangmates](https://github.com/VampiricHQ/fangmates/blob/main/app/controllers/profiles.blood) · `fangmates` | `token` | `/` or `/matches/{other_member}` with the cyclic successor | `/decisions` takes `target` and `choice`. Follow `/` or the newly matched partner's conversation. |

| App | Actions in each shuffled block |
| --- | --- |
| Nightwire | 70 ranked pages, 20 votes, 10 replies |
| Coven | 70 feeds, 10 direct reads, 10 friendship invitations, 10 publications |
| Fangmates | 60 discovery pages, 30 decisions, 10 match opens |

Nightwire and Fangmates each shuffle one simultaneous pair as a unit. Its two distinct IDs share one arrival slot, timestamp and nonzero `race` equal to the first ID. Start them from independent sessions at a barrier. The next slot is empty. Block zero races Sol's votes for story 42 and the reciprocal likes between Mira and Sol.

For a fully successful block require 19 new vote keys and ten valid depth-one replies in Nightwire. Coven adds ten pending edges and ten friends-only posts. Fangmates adds 16 likes, 14 passes and one match. Reconcile partial windows and failures by actual action identity and allowed commit order. Verify both immediate HTTP observations and normalized records after reopening. Only confirmed commits release logical events. A cross-story reply (422), a forbidden post (404) and a nonmember's conversation request (404) are separate mandatory refusal checks. They contribute no timed successes.

## Freeze a schedule

Use `--matrix` for all 54 combinations. Within each app run micro (1 core, 512 MiB), small VPS (1 core, 1 GiB) and standard VPS (2 cores, 4 GiB). Keep the application, workers, helpers and database together in one enforced Linux cgroup including charged file cache. Disable swap, reserve separate generator cores and keep public traffic off the host. Require durable atomic acknowledgements and confirmed provider settings in each mode. Record backend identity, schema, indexes, isolation, pools and durability settings. A provider unable to preserve the same outcomes is ineligible.

Pilot in matrix order. Use `--pilot APP LOWER UPPER` with whole action counts over 60 seconds, zero for an unknown bound. It proposes the next count starting at 600, doubling or halving to establish both bounds, then bisecting until the failing count is within 2% of the passing count. Update lower only on a valid pass and upper only on a measured workload overload. Invalid trials cannot establish a boundary. The command returns `Bracketed` when done or `Unresolved` with exit code 1 if progress is impossible. Each count must keep every race intact across all six seeds. The [schedule](harness/schedule.blood) rounds the common offer down from half the smallest eligible lower count per app and budget to the largest admissible positive count.

Freeze all offers before scoring. Rotate the listed providers left once per round, starting from matrix order, using seeds 1729 through 1734. For each provider run common, lower and upper in order. Restore the fixture and start fresh processes for every pilot and trial. `--warmup APP SIZE [SEED]` emits exactly the first hundred reads in order. Check them serially outside timing, reset counters and start the measured trace from ID 1. Common and lower must pass, upper must fail on workload limits, in every paired round. A disputed bracket requires a documented schedule revision and a repeat.

### Record pilots and reproduce the run order

This section describes the offline planner. To capture real trials use the [campaign workflow](host/CAMPAIGN.md) instead. Its journal ties every window to a raw file and a specific position in the plan. The two journal formats are different.

From `harness/`, create a new directory for each run. Start with the actual release builds, environment record and preflight evidence. Keep their bytes alongside the [pins and receipts](harness/run.blood).

```sh
run=$(mktemp -d)
blood run --frozen -- --pin-template > "$run/pins.json"
touch "$run/pilots.jsonl"
```

Fill every blank in `pins.json` before the first pilot. Use an alphanumeric run ID with optional hyphens or underscores and full lowercase Git revisions. Both Hemocortex database revisions must match the candidate. External database and connector revisions also accept immutable SHA-256 digests. Keep the generated app and provider order. Use 64 lowercase hex digits for each SHA-256.

| Pin | File to hash |
| --- | --- |
| `environment_sha256` | Public build flags, host, filesystem, CPU affinity, swap and provider settings |
| `preflight_sha256` | Reference and quick checks for all 18 pairs, including recovery evidence |
| `driver_sha256` | Release driver binary |
| `app_revisions[].builds_sha256` | Per-app inventory of the six builds, locks and executable digests |
| `provider_revisions[].artifact_sha256` | Database binary, library or image |

Ask for the next pilot. An empty journal starts with 600 Nightwire actions on micro using embedded Hemocortex. Every pilot uses the scored fixture and seed 1729. Run each measurement separately on the isolated host.

```sh
blood run --frozen -- --next-pilot "$run/pins.json" "$run/pilots.jsonl" > "$run/receipt.json"
```

The command prints a receipt template like this one, or `null` when the journal covers the matrix.

```json
{"pins_sha256":"<digest of pins.json>","app":"nightwire","profile":"micro","provider":"hemocortex-embedded","offered":600,"evidence_sha256":"","trial":null,"failure":""}
```

Keep the requested fields unchanged. Set `evidence_sha256` to the digest of that pilot's unique evidence index or failure record. For a measured window, set `trial` to the [Trial](harness/score.blood) object described below and leave `failure` empty. Only a valid measurement exceeding the latency or error limit sets an upper bound. A broken budget, lost durability, failed reconciliation or overloaded generator disqualifies the cell.

If there is no usable measurement, leave `trial` as `null` and set `failure` to `unsupported`, `oom`, `memory-limit`, `missing-process`, `correctness`, `generator-overload`, `interrupted`, `missing-evidence`, `durability`, `budget` or `invalid-trial`. Include a reason and relevant observations in the failure record. Use one writer. The following command checks the whole journal and prints a single accepted line for append.

```sh
blood run --frozen -- --record-pilot "$run/pins.json" "$run/pilots.jsonl" "$run/receipt.json" >> "$run/pilots.jsonl"
```

Repeat from `--next-pilot` until it prints `null`. Archive the exact pins and journal bytes. Freeze before scoring.

```sh
blood run --frozen -- --freeze "$run/pins.json" "$run/pilots.jsonl" > "$run/schedule.json"
```

The schedule lists 54 cases and up to 972 trials in execution order. Each app and seed has one warmup digest and a digest for each distinct trace prefix, including pilots. Use the pinned `inputs.sha256` for fixture hashes. Repeating the command with the same inputs reproduces the schedule bytes. Missing pilots, reordered cells, changed pins and duplicate evidence digests fail before output. Explicit failures or unresolved bounds leave their original positions vacant. The command emits a partial plan with `complete: false` and exits 1. Continue independent cases and retain the failures. An incomplete run cannot support scores.

These commands plan work offline. They trust the supplied summaries and evidence references. Preserve raw data separately and verify it against the frozen plan before drawing conclusions.

## Account for a window offline

`blood run -- --account APP ROUND OFFERED FILE` reads an observation array for one scored window. Supply the one-based round, the scheduled number of logical actions over 60 seconds, and a JSON path. Use the [Observation](harness/driver.blood) fields in ID order.

| Field | Meaning |
| --- | --- |
| `id` | One-based action ID, present exactly once |
| `dispatched_ns` | First dispatch relative to window start |
| `finished_ns` | Final completion or timeout, including any retry |
| `retries` | Zero or one |
| `successful` | Boolean final HTTP outcome |

Schedule independently of response completion. The tool reconstructs slots from the round seed. Each arrival is due at the floor of `slot × 60000000000 / offered` nanoseconds. Include queueing, all attempts and the final response or timeout observation. Keep late completions in the original window. At two seconds elapsed an action counts as a timeout even if a success arrives later. Allow at most one immediate retry of a transient read or a write proven rolled back. Reconcile any missing commit reply before considering retry. An unresolved outcome invalidates the case.

Gaps, split pairs, impossible timings or generator lag over 10 ms invalidate the window. Output includes counts, maximum lag and nearest-rank p50, p95 and p99 in nanoseconds over all actions. Failures include timeouts. Require p95 at most 250 ms and at most 0.1% unexpected failures. A correctness error, out-of-memory event or unenforced budget always invalidates the trial. The command reads a full window into memory.

## Evaluate normalized summaries

`blood run -- --score FILE SHA256` requires a JSON file and its independently recorded lowercase SHA-256 over the exact bytes. [score.blood](harness/score.blood) defines the input types. [verify.blood](harness/verify.blood) checks the following structure before any comparison.

- `Evidence` contains `protocol_sha256`, `dataset` set to `scored`, and `cases` in the exact order emitted by `--matrix`.
- Each case has a `cell` copied from that matrix, `failure` as an empty string, and six `rounds`. For a failed case supply a nonempty reason and an empty array. Preserve the original evidence for every failure.
- Each round supplies one-based `round` and `position`, its `seed`, and three trial objects named `common`, `lower` and `upper`. Position is the provider's place after rotating the listed order left by the zero-based round index.
- A trial supplies integer `offered`, `successes`, `p95_ns`, `peak_bytes` and `max_lag_ns`, plus boolean `budget_enforced`, `durable` and `reconciled`. Counts are totals over the fixed window. Peak bytes cover the entire cgroup.

The validator requires all 54 cases, including MySQL and MongoDB. It checks the frozen schedule, race-safe common offer, passing and failing capacity bounds and declared resource and correctness conditions. A missing or invalid case suppresses every comparison. Preserve failure reasons and continue independent cases. Exit code 1 signals invalid or incomplete evidence. Exit code 2 signals a usage error.

A valid summary produces 36 paired rule evaluations and exit code 0 regardless of outcome. Each Hemocortex mode is compared separately with SQLite and PostgreSQL for each app and budget. A `win` requires over 5% more successful actions at confirmed capacity and over 5% lower common-load p95 **and** peak bytes in every paired round. Integer comparisons preserve strict boundaries. Other outcomes are `tie` for exact equality throughout, `narrow` for consistent improvements short of a required margin, `inferior` for losses on all three measures throughout, and `mixed` otherwise. These labels describe supplied values only.

## Work still required

The three benchmark builders import public fixtures and provision two sessions per actor. Keep these builds on loopback. The public demos retain their normal visitor isolation and character restrictions. The quick verifier exercises a complete block, with concurrent requests only at the paired arrival. The [timed record check](host/README.md#check-records-after-shutdown) also handles partial blocks, concurrent writes and missing replies on all six configurations. [Large fixture restarts](host/CONTROLS.md#large-fixture-restart-checks) cover one block per application on standalone Hemocortex, including one excluded export failure. The new [read verifier](host/VIEWS.md) separately checks all the observed screens against a permitted transaction order. Failed or ambiguous sessions remain ineligible. Large trials across the complete matrix are still required.

Scored trials still need all measured pilots, a frozen multi-round schedule and an isolated host. The earlier cgroup controls used Blood's built-in SQLite configuration. Timed imports now require the native full-sync build. [MySQL and MongoDB](host/NATIVE.md) run inside the app's budget. All 18 of those controls recovered the expected records. One read failed and that control is excluded. These five-second runs on the quick fixture cannot establish capacity.

The [campaign exporter](host/CAMPAIGN.md#export-and-verify-offline) replays every saved window before writing `manifest.json`, `summary.csv` and `results.json`. The standalone `--score` command only evaluates the consistency of a normalized summary. Verify build provenance, the reference workflows and host isolation separately before using any report for a release decision.
