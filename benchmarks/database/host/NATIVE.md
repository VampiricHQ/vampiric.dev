# MySQL and MongoDB under the application budget

All 18 five-second runs on December 30, 2026 recovered the expected records. **17 passed the HTTP and scheduling checks.** The other run returned 503 on Nightwire's scheduled action 42, a ranked read, even after its one allowed retry. Its votes and replies still matched after restart. A user saw an error, so that run is excluded.

Each cell links to a raw report for 100 scheduled actions on the quick fixture. Every run started with 100 members and 1,000 related records, followed by 100 untimed warmup reads. We ran on a shared development machine with Blood 0.0.24. These short controls check accounting and recovered data. They cannot establish speed, sustained capacity or the visibility of every page during a race.

| Application | Database | 512 MiB, 1 CPU | 1 GiB, 1 CPU | 4 GiB, 2 CPUs | Rows after restart |
| --- | --- | ---: | ---: | ---: | ---: |
| Nightwire | MySQL | [100/100](native/micro-nightwire-mysql.json) | [100/100](native/small-vps-nightwire-mysql.json) | [100/100](native/standard-vps-nightwire-mysql.json) | 1,129 |
| Nightwire | MongoDB | [99/100 excluded](native/micro-nightwire-mongodb.json) | [100/100](native/small-vps-nightwire-mongodb.json) | [100/100](native/standard-vps-nightwire-mongodb.json) | 1,129 |
| Coven | MySQL | [100/100](native/micro-coven-mysql.json) | [100/100](native/small-vps-coven-mysql.json) | [100/100](native/standard-vps-coven-mysql.json) | 1,120 |
| Coven | MongoDB | [100/100](native/micro-coven-mongodb.json) | [100/100](native/small-vps-coven-mongodb.json) | [100/100](native/standard-vps-coven-mongodb.json) | 1,120 |
| Fangmates | MySQL | [100/100](native/micro-fangmates-mysql.json) | [100/100](native/small-vps-fangmates-mysql.json) | [100/100](native/standard-vps-fangmates-mysql.json) | 1,131 |
| Fangmates | MongoDB | [100/100](native/micro-fangmates-mongodb.json) | [100/100](native/small-vps-fangmates-mongodb.json) | [100/100](native/standard-vps-fangmates-mongodb.json) | 1,131 |

Nightwire recovered 19 votes and 19 points from 20 submissions, plus ten replies. Coven recovered ten new friendships and ten new posts. Fangmates recovered 30 new decisions and one new match. The extra access and replay checks from the [crash preflight](../profiles/) run separately. In particular, no post-workload unfriend action runs in this timed Coven block.

## Why the first MongoDB audits failed

The [first attempt](native/first-micro-nightwire-mongodb.json) and two diagnostic runs at [512 MiB](native/diagnostic-micro-nightwire-mongodb.json) and [1 GiB](native/diagnostic-small-vps-nightwire-mongodb.json) finished their HTTP actions but failed the restart check. The inspector compared the pre-vote catalog to the reopened catalog. Nightwire creates the receipt collection and its default index on the first vote. The host now allows only that addition while the app runs and compares the full catalog immediately before shutdown to the reopened catalog. These three earlier attempts remain excluded and separate from the 18 runs above.

## Verify without database servers

From this directory run the following command. The [archive reader](archives.blood) regenerates the input records and schedule. It checks the server version and durability settings, process identities, budgets, observation times, HTTP summary, write receipts and both inventories. It also requires a consistent host, app and database executable per build across budgets. The digest covers the filenames followed by LF and the original file bytes in reader order. It detects changed reports without attesting to the machine that produced them.

```sh
blood run --frozen -- --verify-native native 81faf011ac2828691ca1d8c6656009bc50305757efe8af99e2e20ef793eea1c3
```

## Repeat on an isolated Linux x86-64 host

Use the [trial host prerequisites](README.md#run-a-disposable-case) and the [application and helper builds](../profiles/README.md). The measured application executables have the same SHA-256 hashes as the corresponding preflight binaries. Use the source revisions for [Nightwire](https://github.com/VampiricHQ/nightwire/tree/8550a6d7558ded30cb0a2a1783c7098f2150d924), [Coven](https://github.com/VampiricHQ/coven/tree/b0590ea6008681783c612fbabb21754d7782eb8b) and [Fangmates](https://github.com/VampiricHQ/fangmates/tree/bfac810d4562e8ac644e438947260aa62c7d14d4). The [capture host](https://github.com/VampiricHQ/vampiric.dev/tree/d58d57a6719e61d103f1960ea4911ad7220b2690/benchmarks/database/host) preceded the offline reader.

The following commands stage local binaries from the same two pinned images used by the preflight. Docker only supplies files from stopped containers. The service launches the database in the foreground inside the app's cgroup. Running the database in an independent container would miss its resource usage. Use private directories and keep the executable paths absolute. These commands assume the two trusted images are already local.

```sh
set -eu
umask 077
base=/absolute/path/to/checkouts
suite="$base/vampiric.dev/benchmarks/database"
tools=$(mktemp -d)
mysql="$tools/mysql"
mongo="$tools/mongo/bin"
mkdir -p "$mysql/bin" "$mysql/share" "$mysql/lib64/mysql/private" "$mysql/lib64/mysql/plugin" "$mongo"

(
  cd "$mysql"
  cid=$(docker create --pull=never mysql@sha256:40cbe63f35f4ebcf8261d4bf3eceabce8a7d0043fef38b36315206a0c91a60ea)
  trap 'docker rm -v "$cid" >/dev/null' EXIT
  docker cp "$cid:/usr/sbin/mysqld" bin
  docker cp "$cid:/usr/bin/mysql" bin
  docker cp "$cid:/usr/lib64/mysql/private/." lib64/mysql/private
  for lib in libaio.so.1 libncurses.so.6 libtinfo.so.6
  do
    docker cp -L "$cid:/usr/lib64/$lib" lib64/mysql/private
  done
  docker cp "$cid:/usr/lib64/mysql/plugin/component_reference_cache.so" lib64/mysql/plugin
  docker cp "$cid:/usr/share/mysql-8.4/english" share
  docker cp "$cid:/usr/share/mysql-8.4/charsets" share
)
(
  cid=$(docker create --pull=never mongo@sha256:409c6c0c62512e19f2b24460e17d5114ed147d555ef4b782d72c902cb816c81c)
  trap 'docker rm -v "$cid" >/dev/null' EXIT
  docker cp "$cid:/usr/bin/mongod" "$mongo/mongod"
)
(cd "$base/hemocortex/bench/preview/replica" && blood build replica.main --release --frozen -o "$mongo/init_replica")
(cd "$suite/mongodb/inspect" && blood build mongo_inspect.main --release --frozen -o "$mongo/inspect")
cd "$suite/host"
blood build db_host.main --release --frozen -o "$tools/db_host"
```

[MySQL 8.4.13](mysqld.blood) uses a new private data directory, a private Unix socket, a locked root account and a random database login. TCP and the X protocol are disabled. Each of two single-worker web processes owns one MariaDB Connector/C connection. The driver alternates listeners by action index so the two simultaneous writes reach different workers. The verifier checks InnoDB, binary logging, flush-at-commit and binary log synchronization, repeatable read, the server UUID and super-read-only reopen.

[MongoDB 8.0.40](mongod.blood) runs a disposable, **unauthenticated** single-member replica on IPv4 loopback port 27017 with a 0.25 GiB WiredTiger cache. Run it on a trusted, isolated machine without other users or workloads. Only one such case can run at a time. The host refuses an occupied port and checks its own process owns the listening socket before replica setup. The app uses two clients, snapshot transactions and journaled majority acknowledgement. The inspector checks the writable primary, persistent storage, journal activity and indexes. Neither server accepts a caller-supplied endpoint.

New runs give MySQL a 128 MiB InnoDB buffer pool and disable Performance Schema in both Docker preflight and native execution. Apply the same settings to every application and resource budget. This trades away MySQL's internal instrumentation to leave more memory for importing the large fixture. The external driver still measures the full service, including import and recovery. The settings record adds the effective pool size in bytes and the Performance Schema flag. Live sessions require `134217728` and `0`, including after restart. Replay accepts older five-field records from earlier runs. Never combine both profiles in one study.

Choose a short private `TMPDIR` on the disk under test so the MySQL socket path fits in 107 bytes. The recorded driver ran on CPU 8, separate from CPU 0 and its physical core. Adjust these values to the topology. Run each command independently and save stdout, stderr and exit status separately. Keep local diagnostics private. If setup fails before a report exists, retain a separate failure record. A missing report cannot be counted as zero resource use.

```sh
export TMPDIR=/absolute/private/disk-directory
app=nightwire
taskset -c 8 "$tools/db_host" --exercise micro 0 "$app" "$base/$app" mysql quick 1 100 "$mysql/bin"
taskset -c 8 "$tools/db_host" --exercise micro 0 "$app" "$base/$app" mongodb quick 1 100 "$mongo"
```

Repeat for `coven` and `fangmates` and the `small-vps` and `standard-vps` budgets. Each process starts from a new directory and verifies a clean shutdown. The driver reopens the same storage outside the measurement window and compares the logical records. A clean restart is a different experiment from the forced process loss in the preflight.

For the opt-in lifecycle tests, set `DB_HOST_TEST_MYSQL_BIN` to `$mysql/bin`, `DB_HOST_TEST_MONGO_BIN` to `$mongo` and `DB_HOST_TEST_FANGMATES` to `$base/fangmates`. Run `blood test --frozen --engine native`. Each lifecycle test skips unless its own binary directory is set. The PostgreSQL test uses `DB_HOST_TEST_PG_BIN`.
