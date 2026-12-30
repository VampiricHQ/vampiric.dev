# Building the same 252 pages with five static generators

[See the charts](https://vampiric-web.voxel-north-technologies-inc.workers.dev/docs/static/#timings) · [Download the 75 raw timings](generators.csv)

Each build starts a new process. The publication contains 250 short articles, a homepage, an archive, two shared PNGs and a stylesheet. A private draft must stay out of the output. The first run starts with a prepared project and no previous site output. We then run the command again unchanged and once more after revising the newest article.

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

## Publishing and history

The [guide renderer](../../site/ecosystem/app/views/static_comparison.blood) validates all 15 rows and computes medians from [generators.csv](generators.csv). When publishing another run, review the procedure, update the interpretation, table and assertions, then rebuild the site. Keep the tested toolchain and any changes to the workload with each dataset.

[Earlier paired trials](samples.csv) used a development CLI archive with SHA-256 `0a28dbf66cd94a9c6b859bde0eac9d42bda435606603f2d280de11d314a5f5bd` and Gatsby alone. The original [two-generator driver](https://github.com/VampiricHQ/vampiric.dev/tree/193e21ef0b5552cea1c0903c56c9ee0411b2e6c9/benchmarks/static) ran six pairs with alternating order. Its CSV remains available separately at `/benchmarks/results/static-builds.csv`. None of those timings enter the new medians.
