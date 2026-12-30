# Test a small server in Docker

[Read the local results](../results/docker-4g-v1/) or use the steps below to repeat the check. The three applications stay on the local machine. No public ports, domain, remote database or Docker socket enter the container.

The [HTTP 503 investigation](../results/deferred-pages-v1/) replays the original four-slot configuration, compares Hemocortex builds on identical requests and tests eight in-flight slots separately. Its instructions use a separate copy of the application binaries. The qualified suite below keeps the original dependencies and concurrency limits.

The [durable write comparison](../results/durable-inserts-v1/) holds admission at eight slots and measures POST latency separately from the redirected page. It includes the original and optimized trials, excluded attempts and a server trace of journal and directory syncs.

A fresh container shares **4 GiB, two CPUs and no swap** across the app, its database, the HTTP driver and monitoring. Each run checks the kernel limits, effective CPU set, process membership, memory events and application responses. The data directory must be on disk. The controller uses CPUs 0 and 1 for the container. They must belong to different physical cores. The caller runs as an ordinary user with local Docker access. The kit uses the local daemon and an already downloaded Ubuntu image.

The peak covers the container through the database reopen, including setup and fixture import. The CPU counters bracket the request window. A host with more RAM does not change the limit. Other jobs can still affect CPU time and disk latency. Docker also shares the host kernel and storage. Treat these results as unscored. The [isolated campaign](CAMPAIGN.md) has a separate driver, resettable peak counter, multiple budgets, capacity search and six paired rounds. Its journal cannot accept these records.

## Use a prepared kit

Start in `benchmarks/database/host` with Blood 0.0.24. Set `kit` to the absolute path of a trusted local kit. Use a new results directory for each command. The first command below runs the complete unscored matrix sequentially, with 600 actions in one minute per cell. The second illustrates how to repeat one five-second burst of 100 actions. Both use the large fixture and the same seed.

```sh
umask 077
out=$(mktemp -d)
"$kit/db_suite" --docker-suite "$kit" "$out/minutes" minute > "$out/minutes.sha256"
"$kit/db_suite" --docker-suite "$kit" "$out/single" burst nightwire embedded > "$out/single.sha256"
```

The optional filters are `nightwire`, `coven` or `fangmates` followed by `embedded`, `server`, `sqlite`, `postgres`, `mysql` or `mongodb`. Omitting the mode runs all six configurations for that app. The 18 minute-long trials need at least 18 minutes plus setup, fresh imports, warmup and recovery. This command never reserves a scored trial.

The [controller](container_suite.blood) checks the pinned qualification archive, native server tools and selected app binaries. It replays each result and writes a SHA-256 list on standard output. Exit 1 can mean an excluded result or an incomplete run. Preserve the diagnostics locally. A missing observation gets a `.failure` record. Do not treat a missing sample as zero or delete a failed attempt. Inspect the expected files and the exit status alongside the digest list.

## Build a kit

Use Linux x86-64, Bash, a disk-backed directory and the [qualification-v2 build inputs](../results/qualification-v2/README.md#rebuild-on-linux). Compile the [three apps and overlays](../profiles/README.md#build-the-applications) at those revisions in private source checkouts. Set `apps` to the parent of the three built apps, `mongolib` to the MongoDB C Driver 2.5.5 library directory and `kit` to a new private directory. Keep the application MongoDB libraries next to each executable. The app builds use `LD_RUN_PATH='$ORIGIN'` for MongoDB.

```sh
set -eu
umask 077
mkdir -p "$kit"/{apps,bin,libs,native,mysql-client,sqlite-lib}
blood build db_host.main --release --frozen -o "$kit/db_suite"
cp ../inputs.sha256 ../protocol.json "$kit/"
for app in nightwire coven fangmates; do
  dest="$kit/apps/$app"
  mkdir -p "$dest"/{config,tmp}
  cp -R "$apps/$app/public" "$dest/"
  printf '[]\n' > "$dest/config/credentials.json"
  cp "$apps/$app/tmp/"{bench_app,bench_sqlite,bench_mysql,bench_mongo,demo_db} "$dest/tmp/"
  cp -L "$mongolib"/{libbson2.so.2,libmongoc2.so.2} "$dest/tmp/"
done
docker pull ubuntu@sha256:59ece4bf6b7ecc5850550e13c2703fd252715fa4b0108bddb402651f68274c4c
```

The capture binary is separate from the outer controller. To reproduce this archive, build it at [241f403](https://github.com/VampiricHQ/vampiric.dev/tree/241f40349bdca54a419d1922d9e1cae06de7a4dc/benchmarks/database/host). From the same directory run

```sh
src=$(mktemp -d)
git archive 241f40349bdca54a419d1922d9e1cae06de7a4dc:benchmarks/database | tar -x -C "$src"
(cd "$src/host" && blood build db_host.main --release --frozen -o "$kit/bin/db_host")
sha256sum "$kit/bin/db_host"
native="$kit/native"
pg="$native/postgresql"
mysql="$native/mysql"
mongo="$native/mongodb/bin"
```

The recorded binary digest is `1419059909e2002c3016965e70f8bd3a0b7e964c2a4aced402fe6cc53af46b03`. Stage [PostgreSQL](POSTGRES.md) and [MySQL and MongoDB](NATIVE.md#repeat-on-an-isolated-linux-x86-64-host) from the pinned stopped images using the destination paths above. Keep PostgreSQL's relative symlinks and MySQL's private libraries, message catalog and plugin. For the two MongoDB helper builds, unset `LD_RUN_PATH` and set `LIBRARY_PATH` and `LD_LIBRARY_PATH` to `$mongolib`. They use the container's library search path.

The following extra runtime libraries were needed on our build host. Check the [runtime inventory](../results/docker-4g-v1/runtime.sha256) when adapting these paths. Supply the MariaDB client authentication plugin and the matching math library for the pinned SQLite build. The controller mounts the latter for SQLite only.

```sh
mkdir -p "$native/extra"
stage_runtime_libs() (
  image="$1"
  destination="$2"
  shift 2
  cid=$(docker create --pull=never "$image")
  trap 'docker rm -v "$cid" >/dev/null' EXIT
  for soname in "$@"; do
    docker cp -L "$cid:/usr/lib/x86_64-linux-gnu/$soname" "$destination/$soname"
  done
)
stage_runtime_libs postgres@sha256:74935e72241653ca55e0414067e6d8763aceb8a810eb51b452253ec3dcfc4336 "$pg/runtime" \
  libpq.so.5 libgssapi_krb5.so.2 libnuma.so.1 libldap.so.2 liburing.so.2 libreadline.so.8 \
  libkrb5.so.3 libk5crypto.so.3 libkrb5support.so.0 liblber.so.2 libsasl2.so.2 \
  libkeyutils.so.1 libcom_err.so.2 libffi.so.8 libxslt.so.1
stage_runtime_libs mongo@sha256:409c6c0c62512e19f2b24460e17d5114ed147d555ef4b782d72c902cb816c81c "$native/extra" \
  libcurl.so.4 libnghttp2.so.14 libidn2.so.0 librtmp.so.1 libssh.so.4 libpsl.so.5 \
  libgssapi_krb5.so.2 libldap.so.2 liblber.so.2 libsasl2.so.2 libkrb5.so.3 \
  libk5crypto.so.3 libkrb5support.so.0 libkeyutils.so.1 libcom_err.so.2 libgnutls.so.30 \
  libunistring.so.5 libhogweed.so.6 libnettle.so.8 libp11-kit.so.0 libtasn1.so.6 libffi.so.8
cp -L /usr/lib/lib{snappy.so.1,ssl.so.4,crypto.so.4,sasl2.so.3,brotlidec.so.1,brotlienc.so.1,brotlicommon.so.1} "$native/extra/"
cp -L "$mongolib"/{libbson2.so.2,libmongoc2.so.2} "$mongo/"
cp "$mongo"/{libbson2.so.2,libmongoc2.so.2} "$native/extra/"
cp -L /usr/lib/lib{sqlite3.so.0,mariadb.so.3,z-ng.so.2,pcre2-8.so.0,ssl.so.4,crypto.so.4,brotlicommon.so.1,brotlidec.so.1,z.so.1,zstd.so.1,snappy.so.1,sasl2.so.3,lzma.so.5} "$kit/libs/"
cp -L /usr/lib/libm.so.6 "$kit/sqlite-lib/"
cp -L /usr/lib/mysql/plugin/caching_sha2_password.so "$kit/mysql-client/"
(cd "$kit" && sha256sum -c "$OLDPWD/../results/docker-4g-v1/runtime.sha256")
```

Review the mount list in [container_suite.blood](container_suite.blood) before running. The only writable host mounts are newly created temporary directories. Keep the kit separate from credentials, active databases and personal files.
