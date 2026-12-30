# Share and replay a database campaign

The [campaign runner](CAMPAIGN.md) saves a private working directory. Use `--bundle-run` after the last ticket to make a separate copy for publication. It accepts a completed run with explicit failures. A verified archive can still contain a failed or unscored result.

## Make a public copy

Use the same Blood 0.0.24 driver, working directory and shell variables as the [campaign](CAMPAIGN.md#export-and-verify-offline). Keep the final journal SHA-256 separately, for example in the release record. Stop writing to the working directory before copying it. The destination must be new.

```sh
set -eu
umask 077
bundle="$TMPDIR/campaign-public"
sha256sum "$run/journal.jsonl"
# Set JOURNAL_SHA256 from the independently recorded digest.
"$driver" --bundle-run "$run" "$JOURNAL_SHA256" "$bundle"
"$driver" --verify-bundle "$bundle" "$JOURNAL_SHA256"
```

The driver copies only the following files and regenerates the three reports from the copy.

| Files | Evidence |
| --- | --- |
| `protocol.json` and `inputs.sha256` | Workload rules and fixture digests from the checkout |
| `pins.json`, `builds.json` and `environment.json` | Versions, binaries and resource limits |
| `reference/` | Build record, browser checks, paired likes and worker handoffs |
| `preflight/` | 18 recovery checks and their distinct snapshots |
| `frozen.json` and `journal.jsonl` | Schedule and recorded outcomes, including explicit failures |
| `raw/` | One reserved ticket and one capture or failure per attempt |
| `report/` | `manifest.json`, `summary.csv` and `results.json` |

`SHA256SUMS` lists the exact files in sorted order with relative paths. The driver writes it last. Both commands print its SHA-256. Preserve that digest alongside the independent journal digest. A failed copy can leave an incomplete, private destination. Keep that copy offline and choose a new directory after addressing the failure.

The source can contain local drafts, earlier reports and diagnostics. They stay out of the copy. An unexpected file under `raw/` blocks publication. The driver rejects symlinks in the selected inputs, noncanonical recovery records and private paths in build flags. Review free text such as machine and compiler labels before publishing. Keep local setup notes and credentials outside the bundle. Publish any separate build notes alongside the directory.

## Verify offline

Use a checkout at the recorded driver revision with Blood 0.0.24 and its frozen dependencies available locally. Start in `benchmarks/database/host`. Set `bundle` to the received directory and `JOURNAL_SHA256` to the independent digest. The bundle supplies the evidence. Replay still uses the matching generator and verifier from the source checkout and a writable temporary directory. It needs no app checkout, browser or database server.

```sh
set -eu
mkdir -p tmp
blood build db_host.main --release --frozen -o tmp/db_host
tmp/db_host --verify-bundle "$bundle" "$JOURNAL_SHA256"
(cd "$bundle" && sha256sum -c SHA256SUMS)
```

The verifier derives the required filenames from the protocol and journal. It rejects extra files, changed inputs, altered checksums and any report that differs from the replay, even when someone refreshed its checksum. It compares the included protocol and fixture digests with the checkout. Check `gate_failure`, `performance_review` and the case results in `report/results.json` before interpreting the [performance criteria](../protocol.json).

Run the [focused tests](bundle_tests.blood) with `blood test --frozen -k 'B05 public bundle'`. They include 54 simulated interruptions and a previously published minute of observations for privacy checks. They provide no measured capacity result.
