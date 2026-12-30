# Local database runs, December 30, 2026

[Download the CSV](summary.csv) or [inspect the JSON](results.json). These 30 exploratory runs include 9,000 scheduled actions and 102 breakdowns by action type. Five runs were excluded. Every run is still present.

The 18 short runs cover all six configurations. The 12 one-minute runs use standalone Hemocortex on larger fixtures. They test specific changes on a shared development machine. The database versions, application builds, resource limits and offered rates differ across groups. Comparing the short tests with the one-minute tests would give a misleading speed ratio.

| Raw evidence | Windows | Excluded | What the group tested |
| --- | ---: | ---: | --- |
| [Page histories](../../host/VIEWS.md) | 18 | 0 | All 100 scheduled actions per app and provider, 512 MiB |
| [One-minute traffic](../../host/TRAFFIC.md) | 3 | 1 | Each app at 10 actions/s, 1 GiB. Coven returned 429 of 600 successful actions. |
| [Coven feed change](../../host/COVEN.md) | 4 | 2 | The original runs completed 439 and 433 actions. Both runs after the change completed 600. |
| [512 MiB traffic](../../host/MICRO.md) | 3 | 1 | Nightwire hit the memory limit and completed 598 actions. |
| [Nightwire snapshots](../../host/MICRO.md) | 2 | 1 | Both completed 600 actions. The first driver fell 37.29 ms behind its schedule. |

Use `scope=window` in the CSV to count trials. Select `scope=action` to examine reads, votes, replies, posts, friendships, swipes or matches. Resource columns apply to the whole process group and appear only on window rows. A blank means the value does not apply or could not be verified. The JSON keeps action breakdowns under each window.

- **Lower is better** for p50, p95 and p99 latency in nanoseconds, CPU time in microseconds and peak memory in bytes. Percentiles include errors and timeouts. Database-call time can sum overlapping calls.
- **Higher is better** for successful actions at the same offer, duration and budget. Divide successes by `window_ns / 1,000,000,000` for successful actions per second.
- `fixture=scored` identifies the large input size. Every row here has `exploratory=true` and `scored=false`. No row enters the [six-round comparison](../../host/CAMPAIGN.md).
- `failure` reports the first exclusion. The three excluded Coven runs lack complete timing and response evidence. The CSV also preserves their HTTP error counts. A missing history cannot establish what each reader saw, even if the final writes reconcile.

## Reproduce the files

From [the host directory](../../host/) with Blood 0.0.24, run the following offline. The [reader](../../host/control_summary.blood) checks the five archive digests before recomputing totals, latency, the order of observed pages and recovered records where available.

```sh
set -eo pipefail
out=$(mktemp -d)
blood build db_host.main --release --frozen -o "$out/db_host"
"$out/db_host" --audit-controls json | cmp - ../results/controls-v1/results.json
"$out/db_host" --audit-controls csv | cmp - ../results/controls-v1/summary.csv
(cd ../results/controls-v1 && sha256sum -c SHA256SUMS)
"$out/db_host" --audit-window views/nightwire-embedded.json 6e080137713a732d028040e053cbadbff30c4979e1eec88f44f6836b55e7c03d
```

The individual audit returns exit code 1 with a JSON reason for an excluded run. Changed bytes or inconsistent measurements fail verification before output. The aggregate export succeeds when it can reproduce the evidence, including the exclusions.
