# Publishing from an empty cache

Vamp CLI 0.0.4 includes the Studio renderer compiled from
the same Blood source as the generated app. It can publish from a new project
directory without compiling the unmodified starter. [Rebuild behavior and source selection](https://github.com/VampiricHQ/cli/blob/main/STATIC.md)
are part of the CLI. These results were measured with the **development preview** identified
below. The preview predates the final 0.0.4 archive. The [0.0.3 release and earlier exporter experiment](README.md) have their
own measurements.

## 252 pages

[108 command timings](builtin.csv). Median milliseconds over six trials on
31 December 2026 UTC. A lower number means the build finished sooner.

| Generator and input | Clean | Unchanged | One article edited |
| --- | ---: | ---: | ---: |
| Vampiric Web · Hemocortex | 17.5 | 26.1 | 22.9 |
| Vampiric Web · JSON | 11.5 | 17.8 | 17.6 |
| Astro · JSON | 1702.2 | 1294.9 | 1253.1 |
| Eleventy · JSON | 685.7 | 562.6 | 552.8 |
| Hugo · JSON | 76.6 | 80.1 | 68.0 |
| Gatsby · JSON | 18741.6 | 7779.7 | 8003.5 |

## 1,002 pages

[48 command timings](builtin-1000.csv). Median milliseconds over four trials on
the same machine. This run includes the two comparison generators of interest,
Hugo and Eleventy. The workload grew to 1,000 published articles, an index and
an archive. We kept the draft, two shared images and CSS.

| Generator and input | Clean | Unchanged | One article edited |
| --- | ---: | ---: | ---: |
| Vampiric Web · Hemocortex | 104.0 | 135.4 | 124.5 |
| Vampiric Web · JSON | 43.8 | 78.5 | 74.5 |
| Hugo · JSON | 209.3 | 192.7 | 170.5 |
| Eleventy · JSON | 1226.0 | 1379.8 | 1250.4 |

## What is a fair comparison?

- **Publishing from Studio.** Compare the Hemocortex row with the other tools
  to measure the time from launching a build to having a deployable site.
  Each build opens the embedded database, reads a consistent snapshot of the
  published entries and writes all HTML and referenced media. Studio edits
  the database via MCP between the unchanged and edited builds.
- **Identical content source.** Compare the JSON rows for the same serialized
  data, draft, ordering and media. Both Vamp projects have identical generated
  code. The JSON command selects the built-in feed reader with `--feed stories.json`.
  The feed path can run without a database file. The difference between the
  two Vamp rows includes both readers, their validation and data mapping.
  It cannot isolate SQL or disk latency.
- **First build.** Every trial starts in a new directory with no prior site,
  no project exporter, and a new empty `XDG_CACHE_HOME` shared by that trial's
  commands. Installed tools and system caches are warm. The CLI ships a
  general renderer for unchanged Studio starters. There are no compiled
  project files, prepared pages or cached database rows in the input.
  Custom Blood views, edited browser code and unsupported starters can
  require compilation. Use `VAMP_STATIC_CACHE=0` to force compilation.
- **Rebuild.** Each command starts a fresh process. The second command runs
  unchanged and the third follows an edit to the newest story. Creating
  projects, seeding content, installing dependencies, applying the edit and
  verifying files are outside the timer. No watch servers, image transforms
  or browser WASM builds are included. Gatsby also emits hydration assets.
  The actual `vamp new` steps for the two input projects took 66.061 s and
  45.381 s respectively, including locking, checking and boot tests. These
  are single setup observations, excluded for all generators.
- **Scope.** The tests use one shared Linux x64 machine, Ryzen AI 9 HX 370,
  four physical cores, tmpfs and short articles. Other jobs were active and
  the raw timings vary. Avoid using different runs to calculate speedups.
  These tests do not predict watch-mode performance, networked databases,
  complex templates, a cold dependency install or dedicated CI hardware.

The Hemocortex path finished ahead of Hugo and Eleventy in all 30 pairings
of trial and scenario across the two sizes. Its lead was smaller for the
larger site. The driver checks every article and main region, link and archive
order, the absence of draft pages, and the bytes of the two images and CSS.
It also compares the entire output of the two Vamp applications byte for byte
(255 or 1,005 files). We separately checked that bypassing the built-in
renderer produced identical output and changing a Blood view triggered compilation.

## Reproduction

Use [the Linux setup](README.md#reproduce-on-linux) through dependency
installation, stopping before `vamp new`. Use an extracted CLI built with
the publication changes. Keep its `bin/` first on PATH. Use Blood 0.0.24,
Node 22.24.0, npm 11.20.0, Hugo 0.173.2, Eleventy 3.2.0, Astro 7.5.5,
Gatsby 5.16.3 and the checked-in npm locks. Run from `benchmarks/static`
in Bash with a fresh scratch directory. Keep the two brand previews in place.

```bash
set -euo pipefail
unset VAMP_STATIC_CACHE VAMP_WEB VAMP_HC_STUDIO VAMP_DATABASE VAMP_FEED
export BLOOD_JOBS=4 GOMAXPROCS=4 GATSBY_CPU_COUNT=4
export ASTRO_TELEMETRY_DISABLED=1 GATSBY_TELEMETRY_DISABLED=1
blood build --release --frozen static_bench.main -o tmp/run
for count in 250 1000; do
  base="$root/size-$count"
  mkdir -p "$base/input/json"
  cp -a "$root/input/"{hugo,eleventy} "$base/input/"
  (cd "$base/input" && vamp new field_notes --static --hemocortex --no-wasm)
  test -f "$base/input/field_notes/app/models/publication_feed.blood"
  cp -a "$base/input/field_notes" "$base/input/json/"
  if [[ "$count" = 250 ]]; then
    cp -a "$root/input/"{astro,gatsby} "$base/input/"
    tmp/run "$base/input" prepare-matched
    mode=matched
    size=()
    trials=6
    columns=astro_ns,eleventy_ns,hugo_ns,gatsby_ns
  else
    tmp/run "$base/input" prepare-focused "$count"
    mode=focused
    size=("$count")
    trials=4
    columns=hugo_ns,eleventy_ns
  fi
  echo "trial,scenario,first,vamp_ns,json_ns,$columns" > "$base/run.csv"
  for ((trial=1; trial<=trials; trial++)); do
    dest="$base/trial-$trial"
    cp -a "$base/input" "$dest"
    mkdir "$dest/cache"
    XDG_CACHE_HOME="$dest/cache" taskset -c 0-3 tmp/run "$dest" \
      "$mode" "$trial" "${size[@]}" | tee -a "$base/run.csv"
    tmp/run "$dest" "verify-$mode" 1 "${size[@]}"
    rm -rf "$dest/"{eleventy,astro,gatsby}/node_modules
  done
  echo "$base/run.csv"
done
```

Each CSV records wall time in nanoseconds. The initial generator rotates
one position per trial and scenario in column order. Each generator occupies
every position once per scenario. The median averages the middle pair before
rounding to tenths of a millisecond. The focused driver also supports other
article counts with the same four-tool rotation.

### Measured artifacts

Both runs used the same Linux x64 preview executable based on CLI 0.0.3 and
Web 0.0.3. The driver gained the focused option between the two runs.

| Artifact | SHA-256 |
| --- | --- |
| Extracted CLI | `90e14e98403106280b156adf7f314092fb0c75b09df2e29b85a8c6f42280417d` |
| Preview archive | `17ffa321255f83d2c87de9d9eb6854bd3253562029a2d9fae1c69460c1f100fb` |
| Six-way driver | `ac532ffa4e3a4d234bdbdef9af824ca4e9d81ba29f538fb8dd61f7bbecda7501` |
| Four-way driver | `d8dda4e943685b718bf5159829b2c3277d0f32e074ebebfa84b88cbe7a85b7e9` |
