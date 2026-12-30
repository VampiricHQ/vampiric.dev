# MySQL relational preflight

This standalone Blood 0.0.24 package exercises three small SQL transactions
through [vamp_mysql v0.0.1](https://github.com/maplepreneur/vamp_mysql/tree/v0.0.1).
It does not launch the web applications or produce performance measurements.

## Offline checks

Install MariaDB Connector/C 3.x and its development library, `libmariadb`.
The pinned adapter uses native prepared statements and targets little-endian
LP64 systems. Run these commands from this directory.

```sh
blood check --frozen
blood lint
blood test --engine native
```

The offline test rejects out-of-order records and invalid checksums. The live
test skips unless explicitly enabled. An enabled test fails if it cannot reach
its fixture. There is no database fallback.

## Disposable live run

Use a fresh MySQL 8.4 instance for every live run. The test requires an empty
database named `hc_preflight`, user `preflight`, a nonempty password and an
absolute path to a private Unix socket. It changes the test schema to check
migration failures. Keep the instance isolated.

The following Bash commands create a disposable server with networking
disabled. Only a newly allocated socket directory crosses the container
boundary. The parent directory restricts access to the current user.

```sh
umask 077
dir=$(mktemp -d)
mkdir "$dir/socket"
chmod 777 "$dir/socket"
export MYSQL_ROOT_PASSWORD=$(od -An -N24 -tx1 /dev/urandom | tr -d ' \n')
export MYSQL_PASSWORD=$(od -An -N20 -tx1 /dev/urandom | tr -d ' \n')
instance=$(docker run --detach --rm --network none \
  --tmpfs /var/lib/mysql:rw,size=1g \
  --mount type=bind,src="$dir/socket",dst=/var/run/mysqld \
  --env MYSQL_ROOT_PASSWORD --env MYSQL_PASSWORD \
  --env MYSQL_DATABASE=hc_preflight --env MYSQL_USER=preflight \
  mysql:8.4 --skip-networking --socket=/var/run/mysqld/mysql.sock)
unset MYSQL_ROOT_PASSWORD
docker logs "$instance"
```

Wait for initialization to finish and the final server to report that it is
ready for connections. Run the test in the same shell and clean up afterwards,
including after a failed run.

```sh
HC_MYSQL_LIVE=1 HC_MYSQL_SOCKET="$dir/socket/mysql.sock" \
  HC_MYSQL_PASSWORD="$MYSQL_PASSWORD" BLOOD_NO_VERDICT_CACHE=1 \
  blood test --engine native --show-output
unset MYSQL_PASSWORD
docker stop "$instance"
rmdir "$dir/socket" "$dir"
```

## Evidence and limits

The live run passed both tests on MySQL 8.4.13. The test verifies
`innodb_flush_log_at_trx_commit=1`, `sync_binlog=1`, autocommit and foreign
key enforcement. The temporary data directory uses memory-backed storage.
This run checks functionality across reconnects. It provides no physical
crash recovery evidence.

* **Nightwire** starts with tied stories 7 and 42, votes for 42, rejects a
  duplicate vote and an orphan vote, then checks the ranking.
* **Coven** accepts an invitation, rolls back a removal, commits the removal
  and verifies that the remaining friend retains access to post 42.
* **Fangmates** requires both likes for one canonical match. The test rolls
  back the reciprocal like and match, reconnects, retries, rejects a duplicate
  and denies a message from a third character. A final reconnect checks all
  three examples. Prepared bindings include Unicode, a quote, a question
  mark and SQL NULL.

MySQL DDL commits implicitly. The [ledger](ledger.blood) runs one statement
at a time and compares the recorded prefix with the checksums of the eight
[definitions](schema.blood). It checks column order, types, nullability,
keys, references, checks, storage engine and collation through
`information_schema`. The test closes the connection after creating
`votes` but before recording version 3. On reconnect it rejects an extra
column, restores the expected definition, records the missing version and
finishes. Reapplying changes nothing. Further checks deliberately alter a
checksum and an already recorded table.

The verifier covers these fixed definitions with one migrator. General
schema changes, competing migrators, concurrent application traffic and HTTP
parity remain outside this probe.
