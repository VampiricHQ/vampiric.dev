# Can the three example apps keep their data after a crash?

**30 December 2026 · All 18 recovery checks passed.** Each combination completed 100 scheduled actions. After abrupt process termination the recovered records agreed with the independent model. The checks cover process crashes on local disk. They do not simulate power loss or establish a performance ranking.

| Run it on your machine | Example interaction | Browser journeys | Crash recovery |
| --- | --- | ---: | ---: |
| [Nightwire](https://github.com/VampiricHQ/nightwire#run-locally) | Vote twice and confirm one effect on the story score | 6/6 | 6/6 |
| [Coven](https://github.com/VampiricHQ/coven#run-locally) | Revoke access and check the feed and direct link | 6/6 | 6/6 |
| [Fangmates](https://github.com/VampiricHQ/fangmates#run-locally) | Send reciprocal likes and check for one match | 6/6 | 6/6 |

The applications run locally. Each row covers embedded Hemocortex, Hemocortex server, SQLite, PostgreSQL, MySQL and MongoDB. The [protocol](../../protocol.json) fixes these six configurations. SurrealDB appears in the separate [initial comparisons](https://publish.obsidian.md/maplepreneur/blog/hemocortex-first-benchmarks). It was outside this recovery matrix.

## Evidence

- [Five native model checks](reference/builds.json) cover the reference traces, rejected outcomes and recovery after a missing reply. The same file identifies the interactive and benchmark binaries and application locks.
- [18 browser journeys](reference/matrix.csv), [six simultaneous-like checks](reference/pairs.csv) and [three second-worker checks](reference/workers.csv) ran on fresh three-member fixtures. Each CSV contains start and pass records in execution order. The worker checks instrumented private clones.
- [Recovery reports and exports](preflight/) cover 1,800 scheduled actions plus probes. The three independent expected exports match across the six configurations for each app. Read [how the recovery checks work](../../profiles/README.md).
- [Sealed revisions](pins.json), [benchmark builds](builds.json) and the [local environment](environment.json) identify this run. The final driver checked all 18 builds before the first reservation. A clean rebuild reproduced its SHA-256. A prior development build also passed recovery. Mixing its receipts with the final driver failed the digest check, so the full sequence was repeated with the final driver.

The [journal](journal.jsonl) is intentionally empty. This machine was shared. A scored study still needs a quiet, isolated host, a fresh run with its own environment, capacity pilots for 54 cases and six paired rotations. No comparison or change of default follows from these checks.

## Verify without launching a database

From `benchmarks/database/host` with Blood 0.0.24, run the following. The test checks the pin digest and replays the archive. To exercise the CLI, copy the evidence to a private directory and recreate the empty `raw` directory omitted by Git.

```sh
set -eu
umask 077
blood test --frozen qualification_tests.blood
work=$(mktemp -d)
cp -R ../results/qualification-v1 "$work/run"
mkdir "$work/run/raw"
blood build db_host.main --release --frozen -o "$work/db_host"
"$work/db_host" --verify-profiles "$work/run/preflight" d0456e6c90c31966d81bd94aba7e93ef48e77451b329fb823088233437384eee
"$work/db_host" --verify-progress "$work/run" e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
"$work/db_host" --campaign-next "$work/run"
```

Expect `18 cases, 0 failed`, `Verified 0 journal entries. No scores.` and the proposed first pilot of 600 actions for embedded Nightwire on the smallest budget. A request for final results must fail. The SHA-256 of `pins.json` is `68c4bb94e60dc66090b63b250f14f4631df74e310d8a984c286d6181cec68842`.

## Rebuild the checks

Use a fresh run directory and the [campaign guide](../../host/CAMPAIGN.md) at [driver revision 7ca7eca](https://github.com/VampiricHQ/vampiric.dev/tree/7ca7eca84d4638e4ef896ce79d00de56a1308209/benchmarks/database). Stop after `--check-campaign` to reproduce only the preparation. Use the three application revisions from [the pins](pins.json) with [Hemocortex 4e07c23](https://github.com/VampiricHQ/hemocortex/tree/4e07c238b1190094b04fd7dcc5ac42a7da5bd6d0), [the adapter](https://github.com/VampiricHQ/vamp_hemocortex/tree/0bd0f6d1a6d94d0f122654284ea63a4e36800289) and [Vampiric Web](https://github.com/VampiricHQ/web/tree/025a6d850575a88abae239790e97b05513556815). Use `blood pkg fetch` on clean app checkouts and release builds with frozen dependencies.

To reproduce the journey runner, copy [bench/journeys at dd78dfb](https://github.com/VampiricHQ/hemocortex/tree/dd78dfbbebc4431601764e965a7ae5b05fa351b3/bench/journeys) into a new directory outside the workspace. In that copy’s `package.blood` set both Hemocortex revisions and the browser dependency to the full commits below, then run the build.

```sh
blood pkg lock
sha256sum package.blood package.lock
blood check --frozen
blood lint --frozen
blood test --frozen --engine native
blood build db_smoke.main --release --frozen -o "$tools/journeys"
```

| Input | Revision or SHA-256 |
| --- | --- |
| hemocortex and hc_client | `4e07c238b1190094b04fd7dcc5ac42a7da5bd6d0` |
| vamp_browser | `025a6d850575a88abae239790e97b05513556815` |
| Journey package.blood | `d91bd1131ffdc80804107d30265d675f7b26775af92fdb49e8e4ff31f4d9f90c` |
| Journey package.lock | `f04dcd2c4e08ee2a472ec9633938de5e3c239c77050c739fcf6cf90a5c21b17f` |
| MongoDB inspection helper | `02a109e8def9969303af3e0cdefda007ac49e50ee04967c76664d2049ec8d06e` |
| MariaDB Connector/C 3.4.12 | `8edd44c0508194d3a3c713bed32b2286ed4e07c1cfed4c7a048897ade792aa88` |
| SQLite 3.54.1 | `99ad85c87b9c2a461a670a1db545ca17b29d9208fe4e2887a5ff6942f2c2e61a` |
| libmongoc 2.5.5 | `214653167df8c82ea2f90c22cd6f10ff15433aebdb62e9219180213148023178` |
| libbson 2.5.5 | `5577b625bb11ec6a5d33932889dfa8834af8c1b53615c60e9aafe1aa04651a2d` |

The interactive SQLite app used the Blood SQLite package reporting 3.55.0. The recovery overlay linked the system library listed above. For the MongoDB builds we supplied the two shared libraries alongside each app executable and set `LD_RUN_PATH='$ORIGIN'` for linking. The recovery reports identify the PostgreSQL 18.6, MySQL 8.4.13 and MongoDB 8.0.40 images. The native binaries checked for later trials came from those images as described in [POSTGRES.md](../../host/POSTGRES.md) and [NATIVE.md](../../host/NATIVE.md).
