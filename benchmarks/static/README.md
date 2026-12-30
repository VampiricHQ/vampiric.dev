# Static publication benchmark

This fixture measures the time from starting a build process to successful exit. Each run builds 250 published stories, a home page and an archive. A separate draft must remain absent. Two small PNGs are referenced by many stories. There is no image transformation, remote content fetch or GraphQL query.

Vampiric Web uses the static Hemocortex publication starter with compiled daisyUI and plain HTML. Gatsby 5.16.3 uses React 18.3.1 and receives the same stories as local JSON via `createPages`. The two paths do different work. Vampiric reads an embedded database during the build. Gatsby creates a browser bundle and hydration data. This test cannot predict the relative speed of a different application or a new machine without tool caches.

## Reproduce on Linux

For a new run, use Blood 0.0.24 and [Vamp CLI v0.0.3](https://github.com/VampiricHQ/cli/releases/latest). Follow the [installation steps](../../site/README.md) and record your installed version and archive digest. The published samples used an earlier Linux x64 development bundle with SHA-256 `0a28dbf66cd94a9c6b859bde0eac9d42bda435606603f2d280de11d314a5f5bd`. Keep results from different toolchains separate.

Run from `benchmarks/static` on a checkout with the two brand preview images. Use Node 22.24.0 and npm 11.20.0. Pick four physical cores for both builds. Use an empty scratch directory outside the checkout with about 6 GiB free.

```sh
set -euo pipefail
export BLOOD_JOBS=4 GATSBY_CPU_COUNT=4 GATSBY_TELEMETRY_DISABLED=1
root=$(mktemp -d)
mkdir -p tmp "$root/input"
blood check --frozen
blood lint
blood test --engine native
blood build --release --frozen static_bench.main -o tmp/run
cp -a gatsby "$root/input/"
(cd "$root/input/gatsby" && npm ci --no-audit --no-fund)
(cd "$root/input" && vamp new field_notes --static --hemocortex --no-wasm)
tmp/run "$root/input" prepare
printf 'pair,scenario,first,vamp_ns,gatsby_ns\n' > "$root/run.csv"
for pair in 1 2 3 4 5 6; do
  cp -a "$root/input" "$root/$pair"
  taskset -c 0-3 tmp/run "$root/$pair" "$pair" | tee -a "$root/run.csv"
done
```

The driver seeds the private database with Studio’s local MCP tools and makes a matching Gatsby feed. It alternates build order across trials and phases. A first project build has no prior `dist`, Gatsby `public` or Gatsby `.cache`. The second build changes no inputs. Then Studio edits the newest article and the same revision is applied to the JSON feed. Each build runs in its own process. Setup, content changes, copying, dependency installation and output verification happen outside the timer. The machine has warm tool caches and the generated project has already completed its setup checks.

The verifier compares every main region (normalizing image tag endings), checks text, archive order, links, images, CSS bytes and draft exclusion after each pair. Any failed pair stops the run. Command errors can include local paths. Keep the scratch area private.

## Evidence

The [raw pairs](samples.csv) were collected on 30 December 2026 on an AMD Ryzen AI 9 HX 370 running Linux x64 with tmpfs storage. Other test work ran on separate cores. The first-tool column specifies order and durations are in nanoseconds. The static guide validates the trial sequence, computes each median from the middle two of six observations and includes the raw CSV in the generated site.

An earlier smoke run used the older stylesheet and two preliminary pairs. Those trials are excluded. A separate Studio test exposed a separate limit on reading many long bodies together. The starter now batches body reads and relationships separately. The timed fixture contains short articles.
