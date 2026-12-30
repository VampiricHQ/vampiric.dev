# Nightwire with indexed ranking and smaller rollback copies

**Follow-up.** [Tracing the two server errors](../burst-v1/) identified waits inside the database loop. After changing writer admission, four separate runs finished all 600 actions and passed the restart check.

**Embedded Hemocortex finished 600 actions without retries and reopened all 260,174 expected records** when we set `MALLOC_ARENA_MAX=1` for the disposable Linux service. The identical app binary ran out of memory with the host's normal allocator configuration. This is one observation per setting. It merits a repeat on another machine before recommending a default.

The [original comparison](../snapshots-v1/) used the public app pins. On December 30, 2026 we tested a [development engine](https://github.com/VampiricHQ/hemocortex/commit/d4f81931a12ed60da41e973cce4b57054abb9ace) with the same fixture, limits, scheduled requests and commit policy. Explicit inserts can undo appended rows and restore index and identity state. Updates keep a rollback copy of only the modified table. For the ranking read, a three-column index can locate the requested offset directly even when the two sort directions differ.

## What changed in one minute

The app and database shared one CPU, 512 MiB and zero swap. A separate core drove 420 ranking reads, 120 votes and 60 replies over HTTP after 100 warmup reads. All four attempts below used the same release builds of the app and server. The [one-line change](arena.patch) applies to the transient service only. It limits how many arenas the glibc allocator can use. It does not change the database memory limit, transaction isolation or sync policy.

| Hemocortex mode | Allocator | Import | On-time successes | Verified p95 | Peak | Outcome |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| [Embedded](embedded.json) | Host default | — | — | — | — | Out of memory |
| [Server](server.json) | Host default | 8.76 s | 598/600 | — | 402.8 MiB | 2 HTTP failures |
| [Embedded](embedded-arena.json) | One arena | 8.18 s | 600/600 | 53.90 ms | 319.6 MiB | Verified |
| [Server](server-arena.json) | One arena | 8.19 s | 598/600 | — | 402.3 MiB | 2 HTTP failures |

- **Import measures setup.** Loading the same data into the server took 32.06 seconds on the [earlier binary](../snapshots-v1/nightwire-micro/hemocortex-server.json) and 8.76 seconds on the new one with the normal allocator. The earlier import took 3.66× as long. Both timed server trials had errors. This ratio says nothing about sustained request throughput.
- **Shorter response times are better.** In the [verified embedded window](embedded-arena-audit.json), p95 was 11.17 ms for ranking, 73.16 ms for votes and 44.59 ms for replies. The other embedded service hit a 512 MiB lifetime peak and systemd reported `oom-kill` after 16.225 seconds. No complete measurement survived that attempt.
- **Both server attempts failed on the same requests.** A ranked read at action 434 and a reply at action 557 returned 503 with five requests active and no database calls recorded. Neither run could verify the complete page history. The [first](server-audit.json) and [second](server-arena-audit.json) audits retain the errors.
- **No ranking.** The runs were sequential on a shared development machine. The allocator, app build and driver must be matched before comparing engines. These data cannot fill the empty ratios in the six-provider chart.

## Verify the saved windows

With Blood 0.0.24, start in this directory. Verify the checksums before deriving each summary. The embedded failure record is an operator observation. The [archive test](../../host/seek_archive_tests.blood) verifies the report digests independently.

```sh
set -eu
sha256sum -c SHA256SUMS
archive=$PWD
out=$(mktemp -d)
cd ../../host
blood build db_host.main --frozen --release -o "$out/db_host"
for name in server embedded-arena server-arena
do
  file="$archive/$name.json"
  digest=$(sha256sum "$file" | cut -c1-64)
  status=0
  "$out/db_host" --audit-window "$file" "$digest" > "$out/$name.json" || status=$?
  if test "$name" = embedded-arena; then test "$status" = 0; else test "$status" = 1; fi
  cmp "$out/$name.json" "$archive/$name-audit.json"
done
```

## Repeat with a local build

Use Blood 0.0.24 and the [Linux host prerequisites](../../host/README.md) in a private, disk-backed work directory. Run these commands in Bash from the directory containing this README. The patches affect only the disposable checkouts below. They keep the app's usual benchmark overlay, replace four Git package references with their local source packages, and pass one extra environment variable to the transient service.

```sh
set -euo pipefail
umask 077
archive=$PWD
work=$(mktemp -d "$HOME/hc-seek.XXXXXXXX")
cd "$work"
export TMPDIR="$work"
for repo in nightwire hemocortex vamp_hemocortex vampiric.dev
do
  git clone "https://github.com/VampiricHQ/$repo.git"
done
git -C nightwire checkout --detach 9611f4f8dd3d8233ac1b1e59fd1a7aca9a9412eb
git -C hemocortex checkout --detach d4f81931a12ed60da41e973cce4b57054abb9ace
git -C vamp_hemocortex checkout --detach 32d8d1eeb2f31a03eb026b9b77879ca51628fbb0
git -C vampiric.dev checkout --detach 9da825d1d8e77c012e4ea879f0833c7769ff16c4
git -C nightwire apply --unidiff-zero -p0 "$archive/stage.patch"
(
  cd nightwire
  blood pkg fetch
  blood run benchmark/build/main.blood -- --check
  cd tmp/local
  for pkg in engine client server vamp_hemocortex
  do
    src="$work/hemocortex/$pkg"
    if test "$pkg" = vamp_hemocortex; then src="$work/$pkg"; fi
    mkdir "vendor/$pkg"
    for file in "$src"/*.blood
    do
      case "$file" in *_tests.blood) continue ;; esac
      cp "$file" "vendor/$pkg/"
    done
  done
  git -C "$work/nightwire" apply --directory=tmp/local --unidiff-zero -p0 "$archive/workspace.patch"
  blood pkg update
  blood check --frozen
  blood build nightwire.main --frozen -o "$work/nightwire/tmp/bench_app" --release
  blood build demo_db.main --frozen -o "$work/nightwire/tmp/demo_db" --release
)
cd vampiric.dev/benchmarks/database/host
blood build db_host.main --frozen --release -o "$work/standard"
git -C "$work/vampiric.dev" apply --unidiff-zero -p0 "$archive/arena.patch"
blood build db_host.main --frozen --release -o "$work/arena"
for driver in standard arena
do
  for mode in embedded server
  do
    status=0
    taskset -c 8 "$work/$driver" --trial micro 0 nightwire "$work/nightwire" "$mode" scored 1 600 \
      > "$work/$mode-$driver.json" 2> "$work/$mode-$driver.log" || status=$?
    printf '%s %s exit %s\n' "$mode" "$driver" "$status"
  done
done
```

Use different CPU numbers if necessary. Keep the driver on a separate physical core. Investigate empty output in the service journal. A nonzero exit with a complete report still belongs in the record. This archive keeps the original failed attempts.
