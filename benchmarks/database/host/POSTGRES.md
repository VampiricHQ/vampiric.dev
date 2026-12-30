# Stage PostgreSQL 18.6 for a local benchmark

The [B03 archive](../profiles/README.md) reports PostgreSQL `180006`. For the same release on Linux x86-64, use the cached official image below. These commands copy files from a stopped container into a private directory and remove the container. Run them on a disk-backed filesystem that allows execution. Keep the shell open to reuse `$pg`.

```sh
set -eu
umask 077
pg=$(mktemp -d)
v="$pg/lib/postgresql/18"
mkdir -p "$v" "$pg/share/postgresql" "$pg/runtime"
(
  image=postgres@sha256:74935e72241653ca55e0414067e6d8763aceb8a810eb51b452253ec3dcfc4336
  cid=$(docker create --pull=never "$image")
  trap 'docker rm -v "$cid" >/dev/null' EXIT
  docker cp "$cid:/usr/lib/postgresql/18/bin" "$v/"
  docker cp "$cid:/usr/lib/postgresql/18/lib" "$v/"
  docker cp "$cid:/usr/share/postgresql/18" "$pg/share/postgresql/"
  docker cp -L "$cid:/usr/share/postgresql/postgresql.conf.sample" "$pg/share/postgresql/"
  for lib in libxml2.so.2 libicuuc.so.76 libicui18n.so.76 libicudata.so.76 \
             libLLVM.so.19.1 libedit.so.2 libselinux.so.1 libz3.so.4
  do
    docker cp -L "$cid:/usr/lib/x86_64-linux-gnu/$lib" "$pg/runtime/$lib"
  done
)
ln -s lib/postgresql/18/bin "$pg/bin"
ln -s ../../../runtime "$v/runtime"
LD_LIBRARY_PATH="$pg/runtime" "$pg/bin/postgres" --version
LD_LIBRARY_PATH="$pg/runtime" "$pg/bin/pg_config" --sharedir --pkglibdir
```

Expect 18.6 and two paths inside `$pg`. The Debian directory layout lets PostgreSQL locate its bootstrap files, configuration template and modules after relocation. The listed libraries cover the missing dependencies on the test host, including LLVM for the JIT module. Check `ldd` on your own host with the same private library path.

Pass `"$pg/bin"` as the last argument to the [native host](README.md#drive-the-imported-workloads) in `postgres` mode. The host detects `bin/../runtime` and sets the library path only for PostgreSQL commands during initialization, measurement, checks and read-only reopen. No global loader or systemd changes are needed.

To check the lifecycle from this directory, set `app` to the absolute path of a [built Fangmates checkout](../profiles/README.md#build-the-applications).

```sh
DB_HOST_TEST_PG_BIN="$pg/bin" DB_HOST_TEST_FANGMATES="$app" \
  blood test --engine native --frozen postgres_tests.blood
```

The test creates a disposable loopback cluster. The host expects checksums, fsync, synchronous commit and full-page writes enabled with read committed isolation. Record the native server digest separately from the preflight image ID.
