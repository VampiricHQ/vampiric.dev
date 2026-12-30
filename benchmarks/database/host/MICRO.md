# A minute on one CPU and 512 MiB

The public apps now use shared read snapshots in both Hemocortex builds. See [the follow-up trial](../results/snapshots-v1/) for six Nightwire attempts on those revisions, including the two memory failures and two other exclusions.

We scheduled ten actions a second for each Vampiric app with Hemocortex server. Both processes shared one logical CPU, 512 MiB of memory and zero swap. Each run started with 10,000 people and 250,000 related records. After 100 warmup reads we sent 600 actions over one minute. The HTTP driver used a separate physical core. These December 30, 2026 controls ran on a shared development machine.

| Report | Completed | Retries | P95 | Peak memory | CPU time | Reopened rows | Outcome |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [Nightwire](micro-traffic/nightwire-server.json) | 598/600 | 1 | 99.4 ms | 512.0 MiB | 34.79 s | 260,173 | **Excluded** |
| [Coven](micro-traffic/coven-server.json) | 600/600 | 0 | 128.3 ms | 402.6 MiB | 24.27 s | 260,120 | Complete |
| [Fangmates](micro-traffic/fangmates-server.json) | 600/600 | 0 | 107.3 ms | 322.1 MiB | 32.96 s | 260,186 | Complete |

P95 runs from scheduled arrival to final response, including retries, redirects and failures. Shorter is better. Peak memory includes both processes and charged file cache during the timed window. The memory event counters include startup and warmup separately from the timed delta.

## What happened at the limit

Nightwire reached the cgroup ceiling. The kernel recorded 131 `memory.events` increases in the `max` counter during the timed minute. Neither snapshot recorded an out-of-memory kill. The event count measures pressure on allocations. It cannot tell us why a particular HTTP request failed.

One ranking read failed on both attempts. A vote also returned 503. Both actions reported five active clients and zero database calls. Their quick failures count in the distribution, so the p95 number cannot establish the user's wait for a successful action. **The run stays excluded** for both the memory pressure and the failed HTTP requests.

All 60 confirmed replies survived. The reopened store had 113 votes and 113 points, the same as the prediction from acknowledged writes after deduplicating simultaneous votes. The [receipt replay](nightwire_archive.blood) checks generated reply IDs against the recorded POST intervals. It cannot recover a page nobody received.

Coven and Fangmates returned every page without retries or memory events. Their histories account for 720 and 780 transactions respectively. Both matched the reconstructed inventory after an orderly restart.

## Nightwire with shared read snapshots

We [changed the engine](https://github.com/VampiricHQ/hemocortex/commit/17437aef3e80d4a6dae3296966b1d8513d4c45b0) so readers at the same sequence share a catalog under the database mutex. A writer retains the old version only if a reader still needs it. The last reader releases it. Readers can still hold different versions, and writers still need private copies. The change also reuses a composite index key across integer list lookups.

We repeated Nightwire with the same app, host, seed, workload, memory cap and durability settings, changing only the server executable. Both attempts completed all 600 actions without retries or memory ceiling events. Both returned 114 votes, 114 points and 60 new comments, matching the [1 GiB run](TRAFFIC.md) down to the record digest. All 780 transactions in each run were consistent with the observed pages.

| Report | Peak memory | Maximum dispatch lag | P95 | Outcome |
| --- | ---: | ---: | ---: | --- |
| [First](pinned-readers/first.json) | 426.2 MiB | 37.29 ms | 170.5 ms | **Excluded** |
| [Repeat](pinned-readers/repeat.json) | 416.4 MiB | 0.99 ms | 76.3 ms | Complete |

The first driver missed the 10 ms dispatch limit while other work ran on the development machine. These records support a repeatable workload check. There is no eligible before-and-after pair for a latency claim.

## Recalculate

From this directory with Blood 0.0.24, run the following command. Each SHA-256 covers each filename, LF and report bytes in table order.

```sh
blood run --frozen -- --verify-micro-traffic micro-traffic 1234015ad1a41a15a3c6bf28ee8427f8f85eaa84120b73e05f7f814bce5f5419
blood run --frozen -- --verify-pinned-readers pinned-readers a7e65b2118b51d6621445aba2fd53f3bb4d1ede7ec528e3de52598006c04daed
```

The verifier recomputes resource, driver, page and restart checks. It retains a report with a verified `max` event only as an exclusion. The earlier controls still reject any memory pressure.

To repeat, follow the [large fixture setup](TRAFFIC.md#repeat-on-a-disposable-host) with [Hemocortex 320077c](https://github.com/VampiricHQ/hemocortex/tree/320077cab56afcad9296fc7f65ec1e38df5058b6) and replace `--trial small-vps` with `--trial micro`. For the two Nightwire follow-ups build the server at [17437ae](https://github.com/VampiricHQ/hemocortex/tree/17437aef3e80d4a6dae3296966b1d8513d4c45b0) instead. The original binaries, disk checks and host settings are identified in each report. Do not count these fixed-load controls as sustained capacity or compare their p95 numbers across apps as if they ran the same workload.
