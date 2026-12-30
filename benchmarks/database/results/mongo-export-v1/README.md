# Checking a large Nightwire snapshot on MongoDB

**All 600 actions succeeded, and the reopened database matched all 260,174 expected records.** This is a separate local run using [Nightwire 6293ae5](https://github.com/VampiricHQ/nightwire/commit/6293ae5fde2ea1556f921e756a5bf7f38706b0e2). The [original six-provider comparison](../snapshots-v1/) retains its failed MongoDB export. Replacing it with a different executable would invalidate the build manifest.

The first export read successively deeper pages of 100 documents. The exporter failed without a complete snapshot. The failure message did not identify the cause. The revised exporter scans stories and comments by space and ID and scans votes by space, story and member. It retains one transaction and checks for foreign spaces, malformed keys and inconsistent reply counts. Only the offline export changed.

With the [original driver](https://github.com/VampiricHQ/vampiric.dev/tree/9da825d1d8e77c012e4ea879f0833c7769ff16c4/benchmarks/database/host) and MongoDB 8.0.40 we repeated the same 60-second schedule on December 30, 2026. The driver used one logical CPU for the app and database together, 512 MiB, no swap, 100 warmup reads and 600 scheduled actions. The [raw window](mongodb.json) had zero errors and retries. The [audit](mongodb-audit.json) verified the page history and recovered rows. P95 was 24.55 ms and the service peaked at 309.4 MiB. One window cannot establish sustainable throughput.

To replay offline, run these commands from [host](../../host/) with Blood 0.0.24.

```sh
set -eu
dir=../results/mongo-export-v1
out=$(mktemp -d)
blood build db_host.main --release --frozen -o "$out/db_host"
"$out/db_host" --audit-window "$dir/mongodb.json" \
  8bfb90a19d0208f33aede801335e01676f1746cd40442c3bdf06ee887c5ebaba > "$out/report.json"
cmp "$out/report.json" "$dir/mongodb-audit.json"
```

For an independent trial, use the [MongoDB release build](https://github.com/VampiricHQ/nightwire/tree/6293ae5fde2ea1556f921e756a5bf7f38706b0e2/benchmark), [native replica setup](../../host/NATIVE.md) and [fixed-load procedure](../../host/LOAD.md). Retain the new executable digest.
