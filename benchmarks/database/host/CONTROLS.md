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

## Earlier diagnostics

The initial Coven reader joined every post with candidate friendships twice, including a separate feed count. The quick embedded exercise completed 18 of 100 scheduled actions, standalone completed 20 and SQLite completed 31. The revised reader obtains the current member's accepted relationships once, filters posts by authorized IDs and fetches names in a set. In the 512 MiB controls above, all four configurations completed 100 of 100. The differences include query and build changes, and the host load varied. Dividing those counts would not give a throughput multiplier.

A previous Fangmates SQLite exercise completed all 100 actions but dispatched one 12,106,376 ns late. The driver correctly excluded the run. Earlier successful 60-second Fangmates controls preceded the stricter race and worker placement checks. These development runs do not contribute to the table.

The resource probe also refused a missing memory ceiling and a driver sharing a target's physical core. The [delay tests](driver_tests.blood) and [timing tests](live_tests.blood) cover delayed retries, excessive client lag, late observations, unsafe redirects, serial race pairs and incorrect authenticated viewers. The independent quick-state and full crash-recovery comparisons are separate gates.

## Full minute scheduling check

After the migration, a fresh checkout of Coven 110fde5 built the same application and standalone executable hashes. Two additional `--trial micro 0 coven` runs used `quick 1 600` with the driver on CPU 10. [Embedded](minute/embedded.json) completed 600 actions and [standalone](minute/server.json) completed 597. The standalone responses for IDs 171, 175 and 176 returned 503. The maximum dispatch delays were 41,204,869 ns and 213,694,125 ns respectively. Both exceeded the 10 ms ceiling during concurrent compilation. Neither run qualifies for comparison. These separate 60-second diagnostics are outside the 36-file replay above.
