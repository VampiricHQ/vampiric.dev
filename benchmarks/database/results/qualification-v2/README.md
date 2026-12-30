# Do all six configurations recover the same data?

**30 December 2026 · Yes, in all 18 local checks.** The three Vampiric applications used the same [Hemocortex build](https://github.com/VampiricHQ/hemocortex/tree/bc7a0a4cf82acad02de6f2f0d74998df6f2be4f8) in embedded and server mode after the [duplicate vote fix](../duplicates-v1/). We stopped processes abruptly after 100 scheduled actions per case and compared the recovered records with a model independent of the database. Each application produced the same export across all six configurations.

| Local setup | Tested revision | Browser checks | Crash checks | Extra probes per case | Recovered rows per case |
| --- | --- | ---: | ---: | ---: | ---: |
| [Nightwire](https://github.com/VampiricHQ/nightwire#run-locally) | [ff27be3](https://github.com/VampiricHQ/nightwire/tree/ff27be39cc319b32bd52173f5ff9b0729e2fdfa6) | 6/6 | 6/6 | 7 | [1,129](preflight/500c6f3c91323e615ab6bdfa4f4d7120a67ab87a7c70412da9f8c3a44ff1b9bc.jsonl) |
| [Coven](https://github.com/VampiricHQ/coven#run-locally) | [7144c13](https://github.com/VampiricHQ/coven/tree/7144c139775facdbed5b4227eb338073d9757c7d) | 6/6 | 6/6 | 12 | [1,119](preflight/83baf54327110ed0825174254b198aaea3fb841c37c7e7ced986ba616b0b5925.jsonl) |
| [Fangmates](https://github.com/VampiricHQ/fangmates#run-locally) | [7b1f66f](https://github.com/VampiricHQ/fangmates/tree/7b1f66ffbfaf8be6d21642c2a85367036cbddf14) | 6/6 | 6/6 | 10 | [1,131](preflight/a7284a436f512d67b7d33b55d31c40d4f44a4813344ab24514a5d9f77f520be2.jsonl) |

Each row covers Hemocortex embedded, Hemocortex server, SQLite, PostgreSQL, MySQL and MongoDB. [Protocol v3](../../protocol.json) fixes those six configurations. The [initial operation benchmarks](https://github.com/VampiricHQ/hemocortex/tree/main/bench/preview/) cover SurrealDB separately.

## What ran

1. The [reference build record](reference/builds.json) ties five native model checks to the app revisions, lockfiles and executables. We regenerated it after the interactive checks and compared the bytes.
2. [Keyboard and touch](reference/matrix.csv) covered 18 local journeys. In [six races](reference/pairs.csv), simultaneous likes between two members produced exactly one match. [Three instrumented copies](reference/workers.csv) checked that a second worker could read a committed change.
3. The [recovery reports](preflight/) cover 1,800 scheduled actions and 174 additional probes on separate fixtures. See the [process termination and recovery procedure](../../profiles/README.md). This exercises restart on a running host. A power failure can affect storage differently.
4. The driver checked [all 18 builds](builds.json) against the [sealed inputs](pins.json) and [environment](environment.json). An independent rebuild produced the same driver digest. The [earlier run](../qualification-v1/) uses different application, engine and driver revisions.

**No performance scores.** The machine was shared. The [trial journal](journal.jsonl) is empty. Capacity pilots for 54 combinations and six paired rotations still require an isolated host and a fresh run. The recorded response times are diagnostics.

## Replay offline

Run these commands in `benchmarks/database/host` with Blood 0.0.24. Git omits empty directories, so create `raw` in a disposable copy. No database process is required.

```sh
set -eu
umask 077
blood test --frozen qualification_tests.blood
work=$(mktemp -d)
cp -R ../results/qualification-v2 "$work/run"
mkdir "$work/run/raw"
blood build db_host.main --release --frozen -o "$work/db_host"
"$work/db_host" --verify-profiles "$work/run/preflight" 28f6a650f0c81d04c6fa8c7337a2ec6a99d1c872ecbbc60eeac362ed901b5d39
"$work/db_host" --verify-progress "$work/run" e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
"$work/db_host" --campaign-next "$work/run"
```

Expect `18 cases, 0 failed`, `Verified 0 journal entries. No scores.` and a proposed first pilot for embedded Nightwire at 600 actions. The test also checks that a request for final scores fails. The SHA-256 of `pins.json` is `e0f11f1d4a6f2cdc36dcfb3ad2cbbda54c30691eb14102351a3e61cc901d61f8`.

## Rebuild on Linux

Follow the [campaign guide at driver f92a06b](https://github.com/VampiricHQ/vampiric.dev/blob/f92a06bced93928e293df07f086091dd5f7506e3/benchmarks/database/host/CAMPAIGN.md) through `--check-campaign`. Use fresh checkouts of the three revisions above and the [adapter](https://github.com/VampiricHQ/vamp_hemocortex/tree/6f7f7bc57bc3c814ec057a7799df56be6ad95093) and [framework](https://github.com/VampiricHQ/web/tree/025a6d850575a88abae239790e97b05513556815) in their locks. Fetch dependencies before building the release executables.

The journey runner used [these sources](https://github.com/VampiricHQ/hemocortex/tree/382e677e069435cb653c5cc41110f728647cd827/bench/journeys) in a disposable directory. Set the two engine and client revisions and the browser revision in `package.blood` to the values below. Run `blood pkg lock`, `blood check --frozen`, `blood lint --frozen`, `blood test --frozen --engine native` and `blood build db_smoke.main --release --frozen -o "$tools/journeys"`.

| Input | Revision or SHA-256 |
| --- | --- |
| hemocortex and hc_client | `bc7a0a4cf82acad02de6f2f0d74998df6f2be4f8` |
| vamp_browser | `025a6d850575a88abae239790e97b05513556815` |
| Journey package.blood | `8d0166dfe11ca6819670ac3907d922c47aa616ffc54e068d818dee1fb9c11a69` |
| Journey package.lock | `591165efba1ce6367a278a8760fc8a6523b1d527a83521b5e1da92c8fa39f943` |
| MongoDB inspection helper | `02a109e8def9969303af3e0cdefda007ac49e50ee04967c76664d2049ec8d06e` |
| MariaDB Connector/C 3.4.12 | `8edd44c0508194d3a3c713bed32b2286ed4e07c1cfed4c7a048897ade792aa88` |
| SQLite 3.54.1 | `99ad85c87b9c2a461a670a1db545ca17b29d9208fe4e2887a5ff6942f2c2e61a` |
| libmongoc 2.5.5 | `214653167df8c82ea2f90c22cd6f10ff15433aebdb62e9219180213148023178` |
| libbson 2.5.5 | `5577b625bb11ec6a5d33932889dfa8834af8c1b53615c60e9aafe1aa04651a2d` |

The interactive SQLite build reported 3.55.0. The separate recovery build linked SQLite 3.54.1. MongoDB builds used `LD_RUN_PATH='$ORIGIN'` with both shared libraries next to the executables. PostgreSQL 18.6, MySQL 8.4.13 and MongoDB 8.0.40 used the images in the recovery reports. See [PostgreSQL](../../host/POSTGRES.md) and [MySQL and MongoDB](../../host/NATIVE.md) for the native tools staged from those images.
