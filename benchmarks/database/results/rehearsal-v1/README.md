# Nightwire campaign rehearsal

On December 30, 2026, we ran the first three pilot attempts on a shared development machine. The purpose was to test recovery, process limits, failure handling and offline replay. **There is no capacity ranking.** The three attempts use the large fixture, one CPU, 512 MiB with no swap, and an offer of 600 actions over one minute. The load generator ran on a separate physical core.

| Attempt | Result | Evidence |
| --- | --- | --- |
| Hemocortex embedded | The kernel stopped the service at the memory limit. No complete sample exists. | [Failure record](raw/1.json) |
| Hemocortex server | 577 successful actions and 23 errors. The service reached 512 MiB. The recovered inventory matched, but the incomplete page history and memory limit exclude this run. | [Raw report](raw/2.json) |
| SQLite | All 600 actions succeeded. The driver verified the page history and 260,174 rows after reopening. The next proposed offer was 1,200. | [Raw report](raw/3.json) |

The systemd user service for the first attempt reported an OOM kill after 48.8 seconds and a 512 MiB peak. The driver lost the app process before completing its report. We used the existing ticket and `--record-failure` to preserve that outcome. This cause is an operator observation. The offline verifier checks the recorded reason and sequence but cannot independently reconstruct a kernel event without a sample.

The [three-entry journal](journal.jsonl) has two explicit failures and one complete measurement. It has no confirmed lower and upper bounds. No measured rounds took place. Both Hemocortex failures remain in the journal even though the SQLite request rate could advance.

## What was built

The application checkouts were clean at [Nightwire](https://github.com/VampiricHQ/nightwire/tree/1f8f9a1cb0cbd6b1b312087c76913c7bc4011720), [Coven](https://github.com/VampiricHQ/coven/tree/a9ed9392311ca465b78fb841cc506ebdde6e2e93) and [Fangmates](https://github.com/VampiricHQ/fangmates/tree/0344bac72ddd89046e8786c31c244c03a8de9385). We built all 15 binaries using Blood 0.0.24 and the [release workflow](../../profiles/README.md#build-the-applications). The [driver source](https://github.com/VampiricHQ/vampiric.dev/tree/2a97075fbf6f462b7d7b9f4cb16c585171c4b36b/benchmarks/database/host) recorded the app, server and driver executable digests. Use the current verifier for partial journals.

The demo locks select [Hemocortex e68344c](https://github.com/VampiricHQ/hemocortex/tree/e68344cb275d5faeff741c2b19ef74a5cbe32e75). That revision predates the [shared snapshot experiment](../../host/MICRO.md). The two experiments exercise different builds. Each app also vendors web framework code, so retain its full application revision in addition to the shared framework dependency.

The first recovery sweep failed all three MySQL setups in the long scratch path. The original socket pathname was 122 bytes. Shortening the temporary directory and checking its length fixed setup. We restarted all 18 recovery checks with the rebuilt driver and shorter checkout path. [All 18](preflight/) passed and the normalized records matched across providers.

The [build list](builds.json) includes candidate native server hashes for the remaining cases. No timed PostgreSQL, MySQL or MongoDB case ran here. The available native PostgreSQL was 18.7 and Docker preflight used 18.6. A full campaign needs matching versions and fresh pins. The source and connector declarations in [pins.json](pins.json) are operator records. The [environment](environment.json) describes the machine used for this rehearsal.

## Verify without launching any database

Run from [host](../../host/) at the revision containing this archive.

```sh
set -eu
dir=../results/rehearsal-v1
out=$(mktemp -d)
blood build db_host.main --release --frozen -o "$out/db_host"
"$out/db_host" --verify-profiles "$dir/preflight" f23acf086f8bd8a005881e138bd17dfa94ab1420af9e76e873565f6429e6a55b
"$out/db_host" --verify-progress "$dir" 34f88a362c38c1c168d1cae0f3caef93419fffa2d4c8df03771b80e7b45fb03c
"$out/db_host" --campaign-next "$dir"
```

Expect 18 recovery cases with zero failures, three journal entries and a fourth ticket for SQLite at an offer of 1,200 actions. The [regression test](../../host/rehearsal_tests.blood) also checks that final export refuses this unfinished run. Use a fresh directory for a [new campaign](../../host/CAMPAIGN.md).
