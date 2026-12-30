# Native SQLite for the database comparison

This Blood 0.0.24 workspace links Linux LP64 `libsqlite3` for the private [v3](../protocol.json) application trials. The ordinary app builds keep their existing Blood SQLite configuration. Results from that path do not identify the native library or establish full WAL durability.

## Build

Use the three application checkouts at the revisions recorded for the run. Install the SQLite development library and CLI. Run these commands from this directory with the absolute paths to trusted app checkouts.

```sh
blood check --frozen
blood lint --frozen
blood test --frozen
blood test --frozen --engine native
blood run build/main.blood -- /work/fangmates
blood run build/main.blood -- /work/coven
blood run build/main.blood -- /work/nightwire
```

The [builder](build/main.blood) stages a private copy of the chosen app’s benchmark builder and inserts the [native adapter](native.blood) into its temporary workspace. The [overlay](build/stage.blood) checks the constructor counts at preparation, import, server startup, worker startup and export. It requires a frozen build. The result is `tmp/bench_sqlite` in the app checkout. It leaves the normal builds and lockfiles alone. Appending `--check` or `--lint` checks the staged main and adapter sources in place of compilation. Run the app’s own checks separately for its other providers.

Use each app’s existing benchmark instructions with `tmp/bench_sqlite`, a fresh absolute path ending in `.sqlite3` and a new private roster. For example, from Nightwire’s root with `fixture` set to the absolute `nightwire-quick.csv` path, run the following on an isolated local host.

```sh
umask 077
trial=$(mktemp -d "$PWD/tmp/check-XXXXXXXX")
target="$trial/trial.sqlite3"
tmp/bench_sqlite db prepare --database "$target"
tmp/bench_sqlite bench-import --database "$target" --fixture "$fixture" --roster "$trial/sessions"
tmp/bench_sqlite server --database "$target" --port 0 --workers 2
```

After the driver stops the service, reopen the same target.

```sh
tmp/bench_sqlite bench-export --database "$target" > "$trial/records.jsonl"
sqlite3 -readonly "$target" 'SELECT sqlite_version(); PRAGMA journal_mode; PRAGMA integrity_check; PRAGMA foreign_key_check;'
```

Keep session files private. A separate CLI connection can inspect the library, catalog, WAL mode and integrity of the file. It cannot report the per-connection settings of an earlier worker. The adapter checks those in process.

## Commit and isolation settings

The server opens one connection at boot and a separate connection for each worker. Each open requires a thread-safe SQLite library, requests full mutex mode, sets the following pragmas and reads every value back before returning a usable handle. Any mismatch fails that connection.

| Pragma | Required value |
| --- | --- |
| journal_mode | wal |
| synchronous | 2 (FULL) |
| foreign_keys | 1 |
| read_uncommitted | 0 |
| busy_timeout | 500 ms |

Writes begin with `BEGIN IMMEDIATE` and acknowledge only a successful SQLite commit. Deferred read transactions establish their snapshot on the first read. Explicit read-only transactions accept only query operations whose prepared statements pass `sqlite3_stmt_readonly`. The app does not replay ambiguous writes. Automatic checkpointing follows the installed library defaults.

The adapter supports the apps’ integer, boolean, null and UTF-8 text workload. It binds every parameter, copies text into SQLite, validates column bytes and finalizes statements after each use. It refuses unsupported types, embedded NULs and semicolons in individual statements. The application owns all SQL. This is a benchmark adapter with no general SQL parser or statement cache.

Tests cover foreign keys, duplicate keys, Unicode, lock contention, independent snapshots, rollback, stale handles, read-only enforcement, migration replay, successful reopen and builder drift. The [host](../host/) checks the actual application outcomes separately. A clean integrity check or an orderly reopen alone cannot establish crash recovery or a performance ranking.
