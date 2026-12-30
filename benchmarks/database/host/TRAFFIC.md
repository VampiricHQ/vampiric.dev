# Ten actions a second on Hemocortex server

On December 30, 2026, we gave each Vampiric app and Hemocortex server one logical CPU, 1 GiB of memory and zero swap. Each run started with 10,000 people and 250,000 related records. After 100 warmup reads, the client scheduled 600 actions over 60 seconds. The service ran on CPU 0, the driver on CPU 8. They used different physical cores on a shared Linux development machine with btrfs. These exploratory runs cannot establish capacity or rank databases.

| Raw report | Successful actions | Retries | P95 | CPU time | Rows after restart | Complete history |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Nightwire](traffic/nightwire-server.json) | 600/600 | 0 | 95.2 ms | 34.06 s | 260,174 | Yes |
| [Coven](traffic/coven-server.json) | 429/600 | 143 | 789.3 ms | 59.42 s | 260,092 | **Excluded** |
| [Fangmates](traffic/fangmates-server.json) | 600/600 | 0 | 92.7 ms | 31.35 s | 260,186 | Yes |

P95 measures time from the scheduled arrival through the last response, including retries and redirects. Shorter is better. The Coven figure includes failures and only helps diagnose overload.

For Nightwire, 120 vote submissions resulted in 114 votes and 114 points. There were 60 new comments. Fangmates recorded 180 decisions and six new matches. In each case the [page and restart verifier](VIEWS.md) found an order for all 780 timed transactions that explained every response and the final records.

We also ran the three apps with [half the memory](MICRO.md). Nightwire reached the limit. Two follow-ups with shared read snapshots completed all 600 actions each, though the first driver missed the dispatch deadline.

## What failed on Coven

The service used 59.42 CPU seconds during the minute. All 171 unsuccessful actions returned HTTP 503 at five simultaneous actions. They reported no database calls. Of these, 143 reads failed even after a retry. Eight friendship submissions and 20 publication attempts also failed. The client never blindly retries a write.

An HTTP error alone cannot establish whether a write committed. The [offline reader](screens_archive.blood) takes the 52 confirmed friendship requests and 40 confirmed posts, checks the allocated IDs against the response intervals, and [reconstructs the expected rows](../harness/coven_archive.blood). The reopened database matched that prediction. The missing responses still prevent a complete history. We retain the original failure alongside the [paired follow-up](COVEN.md).

## Check the published reports

Run in this directory with Blood 0.0.24. The checksum covers each filename, LF and file bytes in table order.

```sh
blood run --frozen -- --verify-traffic traffic 7505aafcee17e058557f43538b86192580563088380dc1f2cb3b4f13b60381b7
```

## Repeat on a disposable host

Use the [Linux setup](README.md#drive-the-imported-workloads), the [driver](https://github.com/VampiricHQ/vampiric.dev/tree/5c56129b4225a42395d23df0cc2be5e7eedcb0af/benchmarks/database/host), [Hemocortex](https://github.com/VampiricHQ/hemocortex/tree/48061ea1c093711bf18f6a655eebf1228811920e), [Nightwire](https://github.com/VampiricHQ/nightwire/tree/df40a3a77ac3363772fce9509fae560ace95cfe4), [Coven](https://github.com/VampiricHQ/coven/tree/4de5e1f557db204a906fd860269b2b488734e866) and [Fangmates](https://github.com/VampiricHQ/fangmates/tree/bfac810d4562e8ac644e438947260aa62c7d14d4). Build the benchmark apps and driver with the release flags in the setup guide. In each complete app tree place the standalone server at `tmp/demo_db`. The driver checks the executable digests. Use loopback and a private writable directory on the test filesystem.

```sh
set -eu
umask 077
root=/absolute/path/to/checkouts
export TMPDIR=$(mktemp -d "$root/run.XXXXXXXX")
(cd "$root/hemocortex" && blood build hc_server.main --frozen --release -o "$TMPDIR/server")
for app in nightwire coven fangmates
do
  cp "$TMPDIR/server" "$root/$app/tmp/demo_db"
  status=0
  taskset -c 8 "$build/db_host" --trial small-vps 0 "$app" "$root/$app" server scored 1 600 \
    > "$TMPDIR/$app-server.json" 2> "$TMPDIR/$app-server.err" || status=$?
  echo "$status" > "$TMPDIR/$app-server.exit"
done
```

`scored` selects the fixture size. These single rounds have no campaign score. Retain the exit codes and diagnostics for failures, including attempts without a report.
