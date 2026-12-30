# MySQL now imports the large fixture on 512 MiB

All three Vampiric applications completed 600 scheduled actions in one minute and reopened every expected record using MySQL 8.4.13. The original configuration ran out of memory with each app. [Samples from the reproduction](diagnosis/) show the pressure during import. Halving the InnoDB buffer pool still failed on Nightwire. Disabling Performance Schema and keeping the original 128 MiB pool let all three apps finish.

These are **exploratory runs on a shared workstation**. The load was fixed at ten actions per second. Each app ran once with this driver. These measurements establish that the configuration can finish this workload. They give no estimate of maximum throughput or speed relative to Hemocortex. Keep the original failures in the [Nightwire](../writer-v1/), [Coven and Fangmates](../communities-v1/) comparisons.

| App and raw report | Successful actions | Median | P95 | P99 | Timed peak | Recovered records |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Nightwire](nightwire.json) | 600/600 | 11.00 ms | 15.79 ms | 19.01 ms | 368.8 MiB | 260,174 |
| [Coven](coven.json) | 600/600 | 2.94 ms | 16.08 ms | 18.94 ms | 315.0 MiB | 260,120 |
| [Fangmates](fangmates.json) | 600/600 | 2.62 ms | 14.98 ms | 17.39 ms | 351.0 MiB | 260,186 |

Lower latency and memory are better. Latency starts at the scheduled arrival. P95 is the 570th sorted duration. Each service ran with two one-worker web processes and one MySQL daemon sharing a single CPU, 512 MiB and no swap. The limit applied during setup and recovery too. Peak memory in the table covers the timed minute, including file cache. External measurement continued with MySQL's internal instrumentation disabled. There were no HTTP errors, timeouts or retries. The verifier checked the page history and the entire recovered record set.

## What changed

The [capture driver](https://github.com/VampiricHQ/vampiric.dev/tree/dd37837f2454678021269ba17fd3a292fd35c95e/benchmarks/database/host) sets `--performance-schema=OFF` and `--innodb-buffer-pool-size=134217728` for all three apps. Both preflight and native runs check the effective values after startup and restart. InnoDB flush at commit, binary logging, `sync_binlog=1` and repeatable read remain enabled. The native server reopens in super-read-only mode for inspection.

All [18 small process-crash checks](preflight/) passed on the same app revisions before these timed runs. They cover both Hemocortex modes, SQLite, PostgreSQL, MySQL and MongoDB. Only MySQL is measured here. The [build inventory](builds.json), [source and artifact revisions](pins.json) and [host limits](environment.json) bind the trials to the recovery checks. See the [campaign protocol](../../host/CAMPAIGN.md) for the isolated runs still required before ranking providers.

## Reproduce the results

For a local demo with no benchmark setup, follow [Nightwire](https://github.com/VampiricHQ/nightwire#run-locally), [Coven](https://github.com/VampiricHQ/coven#run-locally) or [Fangmates](https://github.com/VampiricHQ/fangmates#run-locally).

For **offline replay**, start in this directory with Blood 0.0.24. The tests validate the recovery reports and exports, rebuild each workload and check the sample digests, driver, app, MySQL executable, settings, host, histories, latency observations and records. They also replay the two diagnostic successes. The four out-of-memory labels are operator observations.

```sh
sha256sum -c SHA256SUMS
cd ../../host
blood test --frozen -k 'B04 replay MySQL imports'
blood test --frozen -k 'B04 retain the MySQL'
```

For **fresh measurements**, use the [pinned driver](https://github.com/VampiricHQ/vampiric.dev/tree/dd37837f2454678021269ba17fd3a292fd35c95e/benchmarks/database/host) and the application revisions in `pins.json`. Follow [campaign preparation](../../host/CAMPAIGN.md#prepare-a-new-run) through `--seal-pins`. Keep the working directory at `benchmarks/database/host`. Run the three independent trials in sequence. Use a new run directory and keep private diagnostics outside it.

```sh
for app in nightwire coven fangmates
do
  taskset -c 8 "$driver" --trial micro 0 "$app" "$apps/$app" mysql scored 1 600 \
    "$native/mysql/bin" > "$run/$app.json"
  digest=$(sha256sum "$run/$app.json" | cut -d' ' -f1)
  "$driver" --audit-window "$run/$app.json" "$digest"
done
```

`scored` selects the large fixture. These reports lack campaign tickets and cannot enter the capacity study. The fresh runs used native release builds with frozen dependencies. Each app linked the same copies of these database libraries.

| Library | SHA-256 |
| --- | --- |
| MariaDB Connector/C 3.4.12 | `8edd44c0508194d3a3c713bed32b2286ed4e07c1cfed4c7a048897ade792aa88` |
| SQLite 3.54.1 | `99ad85c87b9c2a461a670a1db545ca17b29d9208fe4e2887a5ff6942f2c2e61a` |
| libmongoc 2.5.5 | `214653167df8c82ea2f90c22cd6f10ff15433aebdb62e9219180213148023178` |
| libbson 2.5.5 | `5577b625bb11ec6a5d33932889dfa8834af8c1b53615c60e9aafe1aa04651a2d` |
