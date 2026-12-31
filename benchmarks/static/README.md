# Building the same 252 pages with five static generators

The [new built-in renderer comparison](BUILTIN.md) measures the development
CLI from an empty cache at **252 and 1,002 pages**. It covers Studio and the
same JSON feed used by Hugo and Eleventy. The dated measurements below
describe earlier versions.

[See the charts](https://vampiric-web.voxel-north-technologies-inc.workers.dev/docs/static/#timings) · [Download the 75 raw timings](generators.csv)

Each build starts a new process. The publication contains 250 short articles, a homepage, an archive, two shared PNGs and a stylesheet. A private draft must stay out of the output. The first run starts with a prepared project and no previous site output. We then run the command again unchanged and once more after revising the newest article.

The [matched-input experiment](#compare-json-and-studio) adds a second Vampiric Web build. See the [unreleased CLI results](#release-exporter-experiment) for all five generators reading the same JSON and a separate comparison with Studio. The original five-tool timings below used only the Studio workflow for Vampiric Web.

## Results from 30 December 2026

Median elapsed time in milliseconds across five trials, rounded to the nearest millisecond. Lower is faster.

| Generator | First build | No changes | One article edited |
| --- | ---: | ---: | ---: |
| Hugo 0.173.2 | 33 | 30 | 31 |
| Eleventy 3.2.0 | 263 | 257 | 259 |
| Astro 7.5.5 | 609 | 494 | 492 |
| Vampiric Web 0.0.3 | 3,875 | 472 | 482 |
| Gatsby 5.16.3 | 7,612 | 4,372 | 4,321 |

Hugo had the shortest median in each scenario. Vampiric Web took about half as long as Gatsby on a first build and about one ninth as long after an edit. Astro and Vampiric Web had overlapping repeat times. Five trials on one host are too few to draw conclusions from small differences.

## What each command does

- Vamp CLI 0.0.3 builds the static Hemocortex starter using Blood 0.0.24, daisyUI and plain HTML. The exporter reads the embedded database and copies referenced images. Studio edits the database through MCP before the timed edit build.
- [Astro](astro/src/pages/) uses a static catch-all page. [Eleventy](eleventy/src/) paginates a local data module with a Nunjucks template. [Hugo](hugo/content/) creates pages with a content adapter. [Gatsby](gatsby/gatsby-node.js) uses React 18.3.1 and passes page context through `createPages`. These four read matching JSON and copy the same assets. Gatsby additionally produces React hydration files.
- The timer covers each full build command from process launch to successful exit. It excludes package installation, project setup, editing, copying fixtures, verification and deployment. There are no network content queries, image transformations or long-running watch servers. Tool caches are warm. First-build measurements include compiling the Blood exporter. A fresh CI machine, a larger site or different plugins could give different results.

The [Blood driver](main.blood) rotates the starting tool by one position after each scenario and trial. The cyclic order is Vampiric Web, Astro, Eleventy, Hugo and Gatsby. Each tool runs in every position once per scenario. The CSV records the first tool and all elapsed times in nanoseconds. After each group, the verifier compares every main region (normalizing self-closing image syntax), article text, archive order, links, both PNGs and CSS bytes. It rejects draft pages and stops on a mismatch.

## Reproduce on Linux

The measured machine used Linux x64, an AMD Ryzen AI 9 HX 370, four physical cores and tmpfs storage. The installed [Vamp CLI v0.0.3](https://github.com/VampiricHQ/cli/releases/tag/v0.0.3) archive had SHA-256 `ec0241dc5c4c6edd2620704bef98ba0c54323672e94e49c66421e462004d9a68`. Use the [installation guide](../../site/README.md), Blood 0.0.24, Node 22.24.0, npm 11.20.0 and Hugo 0.173.2 on PATH. Start at `benchmarks/static` with the two brand previews present. Pick four physical cores available to your process and allow at least 8 GiB of scratch space.

```sh
set -euo pipefail
export BLOOD_JOBS=4 GOMAXPROCS=4 GATSBY_CPU_COUNT=4
export GATSBY_TELEMETRY_DISABLED=1 ASTRO_TELEMETRY_DISABLED=1
root=$(mktemp -d)
mkdir -p tmp "$root/input"
blood check --frozen
blood lint
blood test --engine native
blood build --release --frozen static_bench.main -o tmp/run
cp -a astro eleventy hugo gatsby "$root/input/"
for tool in astro eleventy gatsby; do
  (cd "$root/input/$tool" && npm ci --no-audit --no-fund)
done
(cd "$root/input" && vamp new field_notes --static --hemocortex --no-wasm)
tmp/run "$root/input" prepare
printf 'trial,scenario,first,vamp_ns,astro_ns,eleventy_ns,hugo_ns,gatsby_ns\n' > "$root/run.csv"
for trial in 1 2 3 4 5; do
  cp -a "$root/input" "$root/$trial"
  taskset -c 0-3 tmp/run "$root/$trial" "$trial" | tee -a "$root/run.csv"
done
echo "$root/run.csv"
```

Keep the scratch directory private. It holds disposable databases and local package installations. The measured Astro and Eleventy fixtures used npm install with exact direct versions to produce the committed locks. Use npm ci to reproduce those resolutions. Use clean fixture directories for every experiment.

## Compare JSON and Studio

### Release exporter experiment

[All 108 command timings](matched.csv) from 30 December 2026. Each cell is a median of six runs in milliseconds. Lower is faster. The two Vampiric Web rows use the **same unreleased CLI** based on 0.0.3. The public 0.0.3 results above remain separate.

| Generator and input | First build | No changes | One article edited |
| --- | ---: | ---: | ---: |
| Vampiric Web · Hemocortex | 5,710.8 | 12.8 | 13.5 |
| Vampiric Web · JSON | 4,577.1 | 10.4 | 10.6 |
| Hugo 0.173.2 · JSON | 40.6 | 39.5 | 35.2 |
| Eleventy 3.2.0 · JSON | 288.5 | 292.2 | 294.3 |
| Astro 7.5.5 · JSON | 684.9 | 606.5 | 644.6 |
| Gatsby 5.16.3 · JSON | 8,870.7 | 5,348.7 | 4,895.9 |

Hugo led the first build. Both Vampiric Web variants finished ahead of Hugo and Eleventy in all six unchanged runs and all six edit runs. Reusing the compiled Blood exporter avoids compiling it again. Each build still reads the current content and writes every page. The two Vampiric Web outputs matched byte for byte across all 255 files at every step. The edit medians differed by 2.9 ms between Hemocortex and JSON. The JSON path also changes how records are filtered, ordered and mapped to views.

These measurements cover 252 small pages on one shared Linux x64 host (Ryzen AI 9 HX 370, cores 0–3, tmpfs). They exclude dependency installation, edits and project creation. Each trial used a new path with no previous output or project exporter. The toolchain and filesystem caches were warm. Both Vampiric Web first builds include native release compilation. There was no WASM build, watch process or image transformation. Other sites, storage, CI and source edits can give different results.

Separately, creating the Hemocortex starter with `vamp new` took 27.571 s in one setup run. After loading the fixture, its first publication at that original path took about 10 ms because setup already compiled the exporter. This observation is outside the table. Copying the project into a fresh directory for each timed trial prevented reuse of that executable. Trial six was restarted before timing when the temporary filesystem ran out of file entries during fixture copying. The completed trials' package copies were removed to free space.

The experiment used Blood 0.0.24, the 0.0.3 Web runtime and the other tool versions in [the Linux setup](#reproduce-on-linux). The measured Linux x64 `vamp` executable had SHA-256 `a0ae652d8f46a7b47158edaff5abb5b12339c2406c463e61492698e1a3122dda` and the driver had SHA-256 `3339b655c243e779b35542560a62ec984580a24dc3d82067de3cc60ec68a94ad`. Use a CLI built with the release exporter changes to exercise reuse. The published 0.0.3 CLI recompiles on every build.

### Reproduce the comparison

The five-tool run measures a complete publishing workflow. It includes opening a Hemocortex journal and querying the published data for Vampiric Web. The other tools parse a local JSON file. To compare the generators on the same input, run the additional Vampiric Web JSON project alongside the original five. Keep both results visible. A difference between the two Vamp builds includes the cost of their different input code and dependencies, including compilation on a first build. It does not measure database latency in isolation.

Both Vamp projects are independent copies of the same generated `field_notes` starter. Both run `vamp build --release` with the same toolchain. The JSON project replaces only [the build entry point](json/static.blood.in) and adds [a feed reader](json/feed.blood.in). The reader filters drafts, uses the feed in reverse insertion order and plans routes with `vamp_web.static_pages`. It validates the PNGs referenced by published stories and copies each digest once. The generated layout, article, index and file-writing functions stay unchanged. The article view accepts a database capability for uncached images. A test implementation fails any SQL call in the JSON build.

Use the same setup and environment as [the five-tool experiment](#reproduce-on-linux). Stop immediately after the `vamp new` command, before preparing data. Keep the generated project name in both directories. From `benchmarks/static`, run

```sh
mkdir "$root/input/json"
cp -a "$root/input/field_notes" "$root/input/json/"
tmp/run "$root/input" prepare-matched
printf 'trial,scenario,first,vamp_ns,json_ns,astro_ns,eleventy_ns,hugo_ns,gatsby_ns\n' > "$root/matched.csv"
for trial in 1 2 3 4 5 6; do
  cp -a "$root/input" "$root/matched-$trial"
  taskset -c 0-3 tmp/run "$root/matched-$trial" matched "$trial" | tee -a "$root/matched.csv"
  # Only the disposable dependencies are unnecessary for verify-matched.
  rm -rf "$root/matched-$trial/"{astro,eleventy,gatsby}/node_modules
done
echo "$root/matched.csv"
```

For an existing, prepared five-tool input with no previous build, use `prepare-json` in place of `prepare-matched`. It checks the four existing feeds before copying their bytes into the additional project. It leaves the original database and feeds untouched.

The order rotates across six positions in CSV column order. `vamp_ns` measures the Studio project and `json_ns` measures the JSON project. Every project runs in each position once per scenario. The six trials produce 18 rows and 108 timings. Each trial starts from a clean copy, then runs unchanged and after one edit. The driver applies the Studio edit via MCP and rewrites the five JSON inputs outside the timer. After every scenario it checks the five feeds against the expected revision, compares the two complete Vamp output directories byte for byte and performs the cross-generator checks described above. Recheck a completed trial with `tmp/run "$root/matched-1" verify-matched 1`. Revision 0 checks an unedited run.

Keep the results separate from `generators.csv` and `samples.csv`. Record the binary version and digest for each experiment. When testing compiler or cache changes, report the state of the compiler caches and whether the generator prepared an executable before the timer started.

## Publishing and history

The [guide renderer](../../site/ecosystem/app/views/static_comparison.blood) validates the 15 rows in [generators.csv](generators.csv) and the 18 rows in [matched.csv](matched.csv) separately. The [unreleased CLI charts](https://vampiric-web.voxel-north-technologies-inc.workers.dev/docs/static/#matched) average the middle two samples before rounding to tenths of a millisecond. When publishing another run, review the procedure, update the interpretation, table and assertions, then rebuild the site. Keep the tested toolchain and any changes to the workload with each dataset.

[Earlier paired trials](samples.csv) used a development CLI archive with SHA-256 `0a28dbf66cd94a9c6b859bde0eac9d42bda435606603f2d280de11d314a5f5bd` and Gatsby alone. The original [two-generator driver](https://github.com/VampiricHQ/vampiric.dev/tree/193e21ef0b5552cea1c0903c56c9ee0411b2e6c9/benchmarks/static) ran six pairs with alternating order. Its CSV remains available separately at `/benchmarks/results/static-builds.csv`. None of those timings enter the new medians.
