# Imported application controls

The [36 raw reports](controls/) test the Blood runner. These exploratory checks ran on a shared Linux development machine. **They establish no database ranking or sustainable request rate.** The machine was also running compiler and fixture jobs. Each control compressed 100 actions into five seconds, after a separate 100-read warmup. The applications use the same round-one quick fixture on each of four SQL configurations. Each gets a new database per trial. No control includes production traffic.

| Service budget | Runs | Successful HTTP actions | Dispatch lag over 10 ms | Runs passing all controls |
| --- | ---: | ---: | ---: | ---: |
| 1 core, 512 MiB | 12 | 1,200 / 1,200 | 5 | 7 |
| 1 core, 1 GiB | 12 | 1,199 / 1,200 | 8 | 3 |
| 2 cores, 4 GiB | 12 | 1,199 / 1,200 | 5 | 7 |
| Total | 36 | 3,598 / 3,600 | 18 | 17 |

All 36 runs reported clear memory events, no action timeouts and between 48 and 51 periodic checks. The standalone Hemocortex process was present in every corresponding service. Its private dirty memory was at least 167,936 bytes and starting it increased the observed group peak above the initial charge in every case.

Two actions returned HTTP 503 even after the permitted read retry. Both are retained. In [Fangmates with standalone Hemocortex](controls/small-vps-fangmates-server.json), action 84 had already received its redirect. The driver retried only the destination GET. Its mutation was never repeated. In [Nightwire with embedded Hemocortex](controls/standard-vps-nightwire-embedded.json), action 38 was a ranked read. That run also exceeded the lag limit. Neither response had complete database timing evidence. There were 19 distinct excluded runs.

## Inspect or reproduce

From this directory with Blood 0.0.24, run the following offline check.

```sh
blood run --frozen -- --verify-controls controls
```

The [reader](controls.blood) checks that all expected cells are present, regenerates the fixture, trace and warmup hashes and verifies the stored action IDs, ordering, overlap, active counts, latency distribution, database timing totals and exclusion classifications. It reports excluded cells even when the saved evidence checks out. It cannot independently certify the reported HTTP responses or the recovered database state. The reports retain `state_checked: false`.

Use the [trial instructions](README.md#drive-the-imported-workloads) to repeat the experiment. For these runs, use `--exercise`, first CPU 0, driver CPU 8 and `quick 1 100`. Loop over Coven, Nightwire, Fangmates and each of `embedded`, `server`, `sqlite`, `postgres` for each profile. Run one case at a time. PostgreSQL came from the Arch Linux 18.7-1 package. Btrfs held the data directories. Each JSON file records the hardware, kernel, resource counters, loaded executable hashes and frozen input hashes. Control timings will vary.

The application overlays correspond to [Coven](https://github.com/VampiricHQ/coven/tree/110fde5/benchmark), [Nightwire](https://github.com/VampiricHQ/nightwire/tree/b8a4e05/benchmark) and [Fangmates](https://github.com/VampiricHQ/fangmates/tree/66152f9/benchmark). These controls used the pre-transfer [adapter pin](https://github.com/VampiricHQ/vamp_hemocortex/tree/80f44d0) and [engine pin](https://github.com/VampiricHQ/hemocortex/tree/860d7cd). The published projects subsequently migrated to [canonical repository URLs](https://github.com/VampiricHQ/vamp_hemocortex/tree/50d2324). The runner was built before adding the offline report reader. Use the saved binary hashes to distinguish these controls from later builds.

## Checks after a clean restart

The [archived samples](reopen/) come from a separate, five-second exercise using the [updated driver](https://github.com/VampiricHQ/vampiric.dev/tree/17afab408f7e2fe868fda5cc140011740fa05929/benchmarks/database/host). We ran each app once against embedded Hemocortex, standalone Hemocortex, full-sync native SQLite and PostgreSQL 18.7. All 12 processes completed 100 actions each, with zero retries, missed pairs or HTTP errors. For each app, all four recovered inventories agreed after shutdown and reopen.

| App | Rows | Selected totals | Canonical SHA-256 |
| --- | ---: | --- | --- |
| Nightwire | 1,129 | 810 comments, 19 votes, 19 points | `500c6f3c91323e615ab6bdfa4f4d7120a67ab87a7c70412da9f8c3a44ff1b9bc` |
| Coven | 1,120 | 810 posts, 210 friendships | `3a59ebb9cdc8b269049d35267f4b85f61adb0d05a290f294a27d7748b3dc521b` |
| Fangmates | 1,131 | 930 decisions, 101 matches | `a7284a436f512d67b7d33b55d31c40d4f44a4813344ab24514a5d9f77f520be2` |

Recompute this archive from the host directory without installing database servers.

```sh
blood run --frozen -- --verify-reopen reopen
```

The [reader](reopen.blood) replays the first quick block from its seed, checks write receipts and overlapping POSTs, recomputes the timing summary and compares both inventories with its own expected rows. This particular archive has all acknowledgements and new IDs in trace order. A different valid ordering can produce a different digest. Replaying a report cannot authenticate its origin or establish what each reader saw mid-request.

To repeat the [live controls](README.md#drive-the-imported-workloads), use `--exercise micro 0` with driver CPU 2 and `quick 1 100` on a compatible topology. The archived build hashes identify the local benchmark binaries. These runs used an active development machine and pre-existing benchmark builds. They carry no performance score or release qualification. The 36 earlier controls and all their exclusions remain separate.

## MySQL and MongoDB restart checks

[The native server controls](NATIVE.md) add 18 runs across all three applications and budgets. They recovered the expected records in all 18 cases. The HTTP driver recorded 1,799 successful actions and one failed read. The archive keeps three earlier Nightwire verification failures separate.

## Large fixture restart checks

We gave the standalone Hemocortex server and each web app one shared CPU core, 1 GiB of memory and no swap. Each trial started with 10,000 members and 250,000 related records. After import and 100 warmup reads the driver scheduled 100 actions over one minute. Each row below describes one run on a shared development machine. A smaller p95 means a shorter wait for the 95th request when the 100 latencies are sorted from shortest to longest.

| Raw report | HTTP successes | p95 | Rows verified after reopen |
| --- | ---: | ---: | ---: |
| [Nightwire, first attempt](reopen-large/nightwire-before.json) | 100/100 | 217.42 ms | Export failed, excluded |
| [Nightwire, fixed export](reopen-large/nightwire.json) | 100/100 | 314.10 ms | 260,029 |
| [Coven](reopen-large/coven.json) | 100/100 | 229.88 ms | 260,020 |
| [Fangmates](reopen-large/fangmates.json) | 100/100 | 152.54 ms | 260,031 |

The first Nightwire store could answer every request, but its export query sorted 200,010 comments before applying the page limit. The 100,000-row limit applies before pagination. We reproduced the failure on an untouched 260,000-row fixture. A separate Coven export failed on its 230,000 starting posts. The fixes bound the rows selected by each query while keeping the same read transaction and engine limits. They run after resource sampling. The different timings cannot be attributed to the export changes.

The repeated Nightwire trial recovered 19 distinct votes and 19 points. Both POSTs for the same vote overlapped and returned 303. Their follow-up reads returned 200. Those two actions took 659 and 702 ms. The run's p95 missed the proposed 250 ms threshold. Coven recovered 230,010 posts and 20,010 friendships. Fangmates recovered 240,030 decisions and 10,001 matches. All three runs had zero retries. The driver still cannot prove every read's visibility during overlapping transactions.

Run the offline check from the host directory. It regenerates the scored fixtures and expected records, checks the archived timings and preserves the failed attempt separately.

```sh
blood run --frozen -- --verify-large reopen-large
```

For the live experiment use the [trial host](https://github.com/VampiricHQ/vampiric.dev/tree/17afab408f7e2fe868fda5cc140011740fa05929/benchmarks/database/host). Build the benchmark app and its bundled `demo_db` in each of [Nightwire](https://github.com/VampiricHQ/nightwire/tree/df40a3a77ac3363772fce9509fae560ace95cfe4/benchmark), [Coven](https://github.com/VampiricHQ/coven/tree/4de5e1f557db204a906fd860269b2b488734e866/benchmark) and [Fangmates](https://github.com/VampiricHQ/fangmates/tree/bfac810d4562e8ac644e438947260aa62c7d14d4/benchmark). The [earlier Nightwire build](https://github.com/VampiricHQ/nightwire/tree/8550a6d7558ded30cb0a2a1783c7098f2150d924/benchmark) reproduces the failed export. Each report records the actual executable digests.

Set `app` to the lowercase application name and `root` to its absolute checkout path. Set `TMPDIR` to a private directory on the storage volume. The driver used logical CPU 8 on a separate physical core. `scored` selects the large fixture only. A single run at 100 actions per minute cannot establish sustained capacity or a comparison between databases.

```sh
taskset -c 8 "$build/db_host" --trial small-vps 0 "$app" "$root" server scored 1 100
```

## Measuring the cost of a vote

[The follow-up experiment](RANK.md) changed how the standalone engine handles updates that move a story in the ranking. The two new baseline runs had p95 latencies of 135.1 and 137.2 ms. The revised runs took 95.2 and 94.5 ms at p95. All four runs completed 100 actions and reopened with 260,029 records. The 314 ms run above is outside these pairs.

## Earlier diagnostics

The initial Coven reader joined every post with candidate friendships twice, including a separate feed count. The quick embedded exercise completed 18 of 100 scheduled actions, standalone completed 20 and SQLite completed 31. The revised reader obtains the current member's accepted relationships once, filters posts by authorized IDs and fetches names in a set. In the 512 MiB controls above, all four configurations completed 100 of 100. The differences include query and build changes, and the host load varied. Dividing those counts would not give a throughput multiplier.

A previous Fangmates SQLite exercise completed all 100 actions but dispatched one 12,106,376 ns late. The driver correctly excluded the run. Earlier successful 60-second Fangmates controls preceded the stricter race and worker placement checks. These development runs do not contribute to the table.

The resource probe also refused a missing memory ceiling and a driver sharing a target's physical core. The [delay tests](driver_tests.blood) and [timing tests](live_tests.blood) cover delayed retries, excessive client lag, late observations, unsafe redirects, serial race pairs and incorrect authenticated viewers. The independent quick-state and full crash-recovery comparisons are separate gates.

## Full minute scheduling check

After the migration, a fresh checkout of Coven 110fde5 built the same application and standalone executable hashes. Two additional `--trial micro 0 coven` runs used `quick 1 600` with the driver on CPU 10. [Embedded](minute/embedded.json) completed 600 actions and [standalone](minute/server.json) completed 597. The standalone responses for IDs 171, 175 and 176 returned 503. The maximum dispatch delays were 41,204,869 ns and 213,694,125 ns respectively. Both exceeded the 10 ms ceiling during concurrent compilation. Neither run qualifies for comparison. These separate 60-second diagnostics are outside the 36-file replay above.
